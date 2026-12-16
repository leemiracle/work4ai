# Page: Overview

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

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/Driver.java](src/org/benf/cfr/reader/Driver.java)
- [src/org/benf/cfr/reader/Main.java](src/org/benf/cfr/reader/Main.java)
- [src/org/benf/cfr/reader/PluginRunner.java](src/org/benf/cfr/reader/PluginRunner.java)
- [src/org/benf/cfr/reader/state/ClassFileRelocator.java](src/org/benf/cfr/reader/state/ClassFileRelocator.java)
- [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java](src/org/benf/cfr/reader/state/ClassFileSourceImpl.java)
- [src/org/benf/cfr/reader/state/DCCommonState.java](src/org/benf/cfr/reader/state/DCCommonState.java)
- [src/org/benf/cfr/reader/util/MiscConstants.java](src/org/benf/cfr/reader/util/MiscConstants.java)
- [src/org/benf/cfr/reader/util/functors/TrinaryFunction.java](src/org/benf/cfr/reader/util/functors/TrinaryFunction.java)
- [src/org/benf/cfr/reader/util/getopt/BadParametersException.java](src/org/benf/cfr/reader/util/getopt/BadParametersException.java)
- [src/org/benf/cfr/reader/util/getopt/GetOptParser.java](src/org/benf/cfr/reader/util/getopt/GetOptParser.java)
- [src/org/benf/cfr/reader/util/getopt/GetOptSinkFactory.java](src/org/benf/cfr/reader/util/getopt/GetOptSinkFactory.java)
- [src/org/benf/cfr/reader/util/getopt/MutableOptions.java](src/org/benf/cfr/reader/util/getopt/MutableOptions.java)
- [src/org/benf/cfr/reader/util/getopt/OptionDecoderParam.java](src/org/benf/cfr/reader/util/getopt/OptionDecoderParam.java)
- [src/org/benf/cfr/reader/util/getopt/Options.java](src/org/benf/cfr/reader/util/getopt/Options.java)
- [src/org/benf/cfr/reader/util/getopt/PermittedOptionProvider.java](src/org/benf/cfr/reader/util/getopt/PermittedOptionProvider.java)
- [src/org/benf/cfr/reader/util/output/DumperFactory.java](src/org/benf/cfr/reader/util/output/DumperFactory.java)

</details>



This document describes how to build, configure, and use CFR as both a command-line decompiler and a programmatic library. For details on CFR's internal architecture and decompilation pipeline, see [Architecture Overview](#3). For information on building CFR from source, see [Building and Installation](#2.1).

---

## Overview

CFR provides two primary interfaces for decompiling Java bytecode:

1. **Command-Line Interface**: Execute CFR as a standalone JAR with command-line arguments.
2. **Programmatic API**: Embed CFR in your application using `CfrDriver` or the legacy `PluginRunner`.

Both interfaces accept:
- Individual `.class` files
- JAR archives (`.jar`)
- WAR archives (`.war`)
- Multi-release JARs (Java 9+)

### Entry Points and Execution Flow

The system initialization revolves around `DCCommonState`, which holds the configuration and class loading logic.

```mermaid
graph TB
    subgraph "Command-Line Entry"
        CLI["java -jar cfr.jar<br/>args[]"]
        MainClass["Main.main()"]
        GetOpt["GetOptParser"]
        CfrDriver["CfrDriver"]
    end
    
    subgraph "Programmatic Entry"
        API["Application Code"]
        PluginRunner["PluginRunner<br/>(deprecated)"]
        CfrDriverAPI["CfrDriver.Builder"]
    end
    
    subgraph "Core Execution"
        DCState["DCCommonState<br/>Global State"]
        Driver["Driver<br/>doClass() / doJar()"]
        ClassSource["ClassFileSourceImpl<br/>Bytecode Loading"]
        DumperFac["DumperFactory<br/>Output Generation"]
    end
    
    CLI --> MainClass
    MainClass --> GetOpt
    GetOpt --> |"parse args"| CfrDriver
    
    API --> PluginRunner
    API --> CfrDriverAPI
    PluginRunner --> DCState
    CfrDriverAPI --> DCState
    CfrDriver --> DCState
    
    DCState --> Driver
    DCState --> ClassSource
    Driver --> DumperFac
```

**Sources:** [src/org/benf/cfr/reader/Main.java:26-55](), [src/org/benf/cfr/reader/PluginRunner.java:25-38](), [src/org/benf/cfr/reader/Driver.java:52-149](), [src/org/benf/cfr/reader/state/DCCommonState.java:33-59]()

---

## Command-Line Usage

### Basic Syntax

```bash
java -jar cfr.jar <class_or_jar_file> [method] [options]
```

The `Main.main()` method [src/org/benf/cfr/reader/Main.java:26-56]() handles the initial entry. It uses `GetOptParser` to process the `args[]` array.

### Argument Parsing

CFR uses a custom argument parser to handle flags and parameters.

```mermaid
graph LR
    Args["String[] args"]
    Parser["GetOptParser"]
    OptData["OptData<br/>isFlag / ArgumentParam"]
    
    subgraph "Argument Types"
        Flags["Flags<br/>--help<br/>--version"]
        Params["Parameters<br/>--outputdir dir<br/>--methodname name"]
    end
    
    PositionalList["List&lt;String&gt;<br/>Files to analyze"]
    NamedMap["Map&lt;String, String&gt;<br/>Parsed options"]
    
    Options["OptionsImpl<br/>Configuration Object"]
    
    Args --> Parser
    Parser --> OptData
    OptData --> Flags
    OptData --> Params
    
    Parser --> PositionalList
    Parser --> NamedMap
    NamedMap --> Options
```

The `GetOptParser.parse` method [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:88-101]() returns a `Pair` containing the positional file arguments and the populated `Options` object. If no files are provided, an `IllegalArgumentException` is thrown [src/org/benf/cfr/reader/Main.java:35-37]().

**Sources:** [src/org/benf/cfr/reader/Main.java:26-55](), [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:13-101](), [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java:1-20]()

### Execution Flow

Once arguments are parsed, `CfrDriver` triggers the analysis.

1. **JAR Processing**: `Driver.doJar` [src/org/benf/cfr/reader/Driver.java:114-149]() handles archives, loading content via `DCCommonState.explicitlyLoadJar` [src/org/benf/cfr/reader/state/DCCommonState.java:140-179]().
2. **Class Processing**: `Driver.doClass` [src/org/benf/cfr/reader/Driver.java:52-112]() handles individual files, performing top-level analysis via `ClassFile.analyseTop`.

**Sources:** [src/org/benf/cfr/reader/Driver.java:52-149](), [src/org/benf/cfr/reader/state/DCCommonState.java:140-179]()

---

## Programmatic API

### CfrDriver API (Recommended)

The primary programmatic entry point is `CfrDriver`. It is instantiated using a builder that allows passing a custom `ClassFileSource` or pre-built `Options` [src/org/benf/cfr/reader/Main.java:53-54]().

### PluginRunner API (Deprecated)

The `PluginRunner` [src/org/benf/cfr/reader/PluginRunner.java:25-130]() is a legacy wrapper often used for IDE plugins. It encapsulates `DCCommonState` and provides methods like `getDecompilationFor(classFilePath)` [src/org/benf/cfr/reader/PluginRunner.java:111-120]().

```mermaid
graph TB
    App["Application Code"]
    
    subgraph "PluginRunner Internals"
        PluginRunner["PluginRunner"]
        InitState["initDCState()"]
        DCState["DCCommonState"]
        DumperFac["PluginDumperFactory"]
    end
    
    App --> PluginRunner
    PluginRunner --> InitState
    InitState --> DCState
    PluginRunner --> |"analyse"| DumperFac
    DumperFac --> |"output"| StringBuilder["StringBuilder"]
```

**Sources:** [src/org/benf/cfr/reader/PluginRunner.java:25-130](), [src/org/benf/cfr/reader/api/CfrDriver.java:1-20]()

---

## Configuration and State Management

### Global State: DCCommonState

`DCCommonState` [src/org/benf/cfr/reader/state/DCCommonState.java:33-59]() is the central registry for the analysis session. It manages:
- **Class Cache**: Prevents redundant loading of the same type.
- **Class File Source**: The abstraction for reading bytes from files, JARs, or memory [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java:33-55]().
- **Options**: The immutable configuration for the session.

### Multi-Release JAR Support

CFR supports Java 9+ multi-release JARs by detecting the `Multi-Release` manifest attribute [src/org/benf/cfr/reader/state/DCCommonState.java:134-138](). It uses a regex [src/org/benf/cfr/reader/util/MiscConstants.java:33]() to extract versioned classes from `META-INF/versions/`.

**Sources:** [src/org/benf/cfr/reader/state/DCCommonState.java:33-179](), [src/org/benf/cfr/reader/util/MiscConstants.java:28-33]()

---

## Configuration Options

Options are defined in `OptionsImpl` and validated by `GetOptParser`.

### Option Types
- **Flags**: Simple boolean toggles (e.g., `--help`, `--version`) [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:158-160]().
- **Arguments**: Parameters requiring a value (e.g., `--outputdir <dir>`) [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:161-175]().

### Validation
If an invalid value is provided, CFR throws a `BadParametersException` [src/org/benf/cfr/reader/util/getopt/BadParametersException.java:3-18](), which includes the valid range description for that specific option.

**Sources:** [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:146-192](), [src/org/benf/cfr/reader/util/getopt/Options.java:3-10](), [src/org/benf/cfr/reader/util/getopt/MutableOptions.java:8-43]()

---

## Build Configuration

CFR is built using Maven. The build process is configured to target Java 1.6 for maximum compatibility.

- **Main Class**: `org.benf.cfr.reader.Main` is specified in the JAR manifest.
- **CI/CD**: GitHub Actions (defined in `.github/workflows/maven.yml`) automates the build and runs the decompilation test suite.

For detailed build instructions, see [Building and Installation](#2.1).

---

# Page: Building and Installation

# Building and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/maven.yml](.github/workflows/maven.yml)
- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [decompilation-test/src/org/benf/cfr/test/DecompilationTest.java](decompilation-test/src/org/benf/cfr/test/DecompilationTest.java)
- [decompilation-test/src/org/benf/cfr/test/DecompilationTestImplementation.java](decompilation-test/src/org/benf/cfr/test/DecompilationTestImplementation.java)
- [decompilation-test/test-data-expected-output/classes/TryTest1.10.expected.java](decompilation-test/test-data-expected-output/classes/TryTest1.10.expected.java)
- [decompilation-test/test-data-expected-output/classes/TypeArgTestCharIndex.8.expected.java](decompilation-test/test-data-expected-output/classes/TypeArgTestCharIndex.8.expected.java)
- [decompilation-test/test-specs/classes.xml](decompilation-test/test-specs/classes.xml)
- [pom.xml](pom.xml)
- [src/org/benf/cfr/reader/bytecode/AnalysisResult.java](src/org/benf/cfr/reader/bytecode/AnalysisResult.java)
- [src/org/benf/cfr/reader/bytecode/AnalysisResultFromException.java](src/org/benf/cfr/reader/bytecode/AnalysisResultFromException.java)
- [src/org/benf/cfr/reader/bytecode/AnalysisResultSuccessful.java](src/org/benf/cfr/reader/bytecode/AnalysisResultSuccessful.java)
- [src/org/benf/cfr/reader/entities/attributes/AttributeTypeAnnotations.java](src/org/benf/cfr/reader/entities/attributes/AttributeTypeAnnotations.java)
- [src/org/benf/cfr/reader/util/graph/AbstractGraphVisitorFI.java](src/org/benf/cfr/reader/util/graph/AbstractGraphVisitorFI.java)
- [src/org/benf/cfr/reader/util/graph/GraphVisitor.java](src/org/benf/cfr/reader/util/graph/GraphVisitor.java)
- [src/org/benf/cfr/reader/util/graph/GraphVisitorDFS.java](src/org/benf/cfr/reader/util/graph/GraphVisitorDFS.java)
- [src/org/benf/cfr/reader/util/output/SinkSummaryDumper.java](src/org/benf/cfr/reader/util/output/SinkSummaryDumper.java)

</details>



## Purpose and Scope

This document explains how to build CFR from source using Maven, including prerequisites, dependencies, build configuration, and the artifacts produced. It also covers the CI/CD integration via GitHub Actions and the specialized decompilation test suite used to verify output consistency.

---

## Prerequisites

### Java Requirements

CFR is built with extreme backward compatibility, allowing it to run on legacy environments while decompiling modern Java features.

| Component | Java Version |
|-----------|--------------|
| Source Compatibility | Java 1.6 |
| Target Compatibility | Java 1.6 |
| Test Source/Target | Java 8 |
| Javadoc (JDK 9+) | HTML5 format |

**Sources:** [pom.xml:116-118](), [pom.xml:31-35]()

**Note on JAVA_HOME:** If compilation fails with a `maven-compiler-plugin` error, ensure `JAVA_HOME` points to a JDK that still supports Java 1.6 source/target options (such as JDK 8 or JDK 11). Maven versions >= 3.3.1 themselves require Java 1.7 to run. [README.md:30-32]()

### Build Tool

Apache Maven 3.x or later is required.

---

## Building from Source

### Basic Build Process

```bash
# Clone the repository with submodules (required for tests)
git clone --recurse-submodules https://github.com/leibnitz27/cfr.git
cd cfr

# Build with Maven
mvn clean package
```

The `package` goal performs the complete build lifecycle, including metadata injection and testing. [README.md:28-29]()

### Build Output Artifacts

The build produces the following artifacts in the `target/` directory:

| Artifact | Description | Manifest Entry |
|----------|-------------|----------------|
| `cfr-[version].jar` | Main executable JAR | Main-Class: `org.benf.cfr.reader.Main` |
| `cfr-[version]-sources.jar` | Source code JAR | N/A |
| `cfr-[version]-javadoc.jar` | API documentation | Limited to `org.benf.cfr.reader.api` |

**Sources:** [pom.xml:128-140](), [pom.xml:143-153](), [pom.xml:156-178]()

---

## Project Structure and Build Pipeline

CFR uses a non-standard directory layout to separate the core decompiler from the test suite and templates.

```mermaid
graph TB
    subgraph "Source Space"
        SRC["src/ (Main Source)"]
        TMPL["src-templates/ (Metadata Templates)"]
        TEST_SRC["decompilation-test/src/ (Test Logic)"]
        TEST_DATA["decompilation-test/test-data/ (Bytecode Submodule)"]
    end
    
    subgraph "Maven Lifecycle Entities"
        GIT_PLUG["git-commit-id-plugin"]
        TMPL_PLUG["templating-maven-plugin"]
        COMP_PLUG["maven-compiler-plugin"]
        SURE_PLUG["maven-surefire-plugin"]
    end
    
    subgraph "Build Artifacts"
        JAR["target/cfr-0.153-SNAPSHOT.jar"]
        CLASSES["target/classes/org/benf/cfr/reader/Main.class"]
    end

    TMPL --> TMPL_PLUG
    GIT_PLUG --> TMPL_PLUG
    TMPL_PLUG --> COMP_PLUG
    SRC --> COMP_PLUG
    COMP_PLUG --> CLASSES
    CLASSES --> SURE_PLUG
    TEST_SRC --> SURE_PLUG
    TEST_DATA --> SURE_PLUG
    SURE_PLUG --> JAR
```

**Sources:** [pom.xml:72-73](), [pom.xml:106](), [pom.xml:76-110]()

### Build Metadata Injection
CFR injects Git revision and version info into the source via `templating-maven-plugin`. It filters files in `src-templates/` to produce final Java classes. [pom.xml:95-110]()

---

## Decompilation Test Suite

CFR employs a rigorous regression testing system that compares current decompilation output against "expected" "gold" files.

### Test Data Architecture

The test data (binary `.class` and `.jar` files) is maintained in a separate repository linked as a submodule at `decompilation-test/test-data`. [README.md:42](), [.gitmodules:1-5]()

| Component | Path | Description |
|-----------|------|-------------|
| **Test Specs** | `decompilation-test/test-specs/classes.xml` | XML defining which classes to test and with what options. |
| **Expected Output** | `decompilation-test/test-data-expected-output/` | `.expected.java` files containing the verified decompilation. |
| **Actual Output** | `target/cfr-test-failures-diff/` | Unified diffs generated on test failure. |

**Sources:** [decompilation-test/test-specs/classes.xml:1-41](), [decompilation-test/src/org/benf/cfr/test/DecompilationTestImplementation.java:84-98]()

### Test Execution Flow

```mermaid
graph TD
    A["DecompilationTest (JUnit 5)"] --> B["ClassFileTestDataProvider"]
    B -->|"Parse"| C["test-specs/classes.xml"]
    C --> D["Parameterized Test Run"]
    D --> E["DecompilationTestImplementation.assertClassFile()"]
    E --> F["CfrDriver.processClass()"]
    F --> G["Compare Actual vs Expected"]
    G -->|"Mismatch"| H["Generate Unified Diff"]
    H --> I["java-diff-utils"]
```

**Sources:** [decompilation-test/src/org/benf/cfr/test/DecompilationTest.java:14-20](), [decompilation-test/src/org/benf/cfr/test/DecompilationTestImplementation.java:129-165]()

### Configuration via Options Files
Individual tests can be customized using `.options` files. For example, `MyClass.options` might contain `renameillegalidents true` to enable specific decompiler behaviors for that test case. [README.md:54-60]()

---

## CI/CD Setup (GitHub Actions)

CFR uses GitHub Actions for continuous integration, defined in `.github/workflows/maven.yml`.

### Workflow Steps
1. **Checkout:** Clones the repository including the `test-data` submodule. [.github/workflows/maven.yml:13-17]()
2. **Java Setup:** Configures a JDK 8 (Temurin) environment. [.github/workflows/maven.yml:19-24]()
3. **Build & Verify:** Executes `mvn clean verify`. [.github/workflows/maven.yml:26-28]()
4. **Artifact Upload:** If tests fail, the workflow uploads the `decompilation-test-failures-diff` artifact from `target/cfr-test-failures-diff`. [.github/workflows/maven.yml:30-37]()

---

## Dependencies

### Runtime
**Zero dependencies.** CFR is a "fat" JAR by design, containing no external runtime dependencies to ensure maximum portability. [pom.xml:55-69]()

### Build & Test
| Group ID | Artifact ID | Scope | Purpose |
|----------|-------------|-------|---------|
| `org.junit.jupiter` | `junit-jupiter` | `test` | Unit testing framework. |
| `io.github.java-diff-utils` | `java-diff-utils` | `test` | Generating diffs for test failures. |

**Sources:** [pom.xml:56-68]()

---

## Running the Built Decompiler

Once built, you can run CFR directly from the `target/classes` directory or using the packaged JAR.

**Command Line:**
```bash
java -cp target/classes org.benf.cfr.reader.Main java.lang.Object
```
**Sources:** [README.md:33-37]()

The main entry point is `org.benf.cfr.reader.Main`. [pom.xml:133]()

---

# Page: Command-Line Usage

# Command-Line Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/Driver.java](src/org/benf/cfr/reader/Driver.java)
- [src/org/benf/cfr/reader/Main.java](src/org/benf/cfr/reader/Main.java)
- [src/org/benf/cfr/reader/PluginRunner.java](src/org/benf/cfr/reader/PluginRunner.java)
- [src/org/benf/cfr/reader/state/ClassFileRelocator.java](src/org/benf/cfr/reader/state/ClassFileRelocator.java)
- [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java](src/org/benf/cfr/reader/state/ClassFileSourceImpl.java)
- [src/org/benf/cfr/reader/state/DCCommonState.java](src/org/benf/cfr/reader/state/DCCommonState.java)
- [src/org/benf/cfr/reader/util/MiscConstants.java](src/org/benf/cfr/reader/util/MiscConstants.java)
- [src/org/benf/cfr/reader/util/functors/TrinaryFunction.java](src/org/benf/cfr/reader/util/functors/TrinaryFunction.java)
- [src/org/benf/cfr/reader/util/getopt/BadParametersException.java](src/org/benf/cfr/reader/util/getopt/BadParametersException.java)
- [src/org/benf/cfr/reader/util/getopt/GetOptParser.java](src/org/benf/cfr/reader/util/getopt/GetOptParser.java)
- [src/org/benf/cfr/reader/util/getopt/GetOptSinkFactory.java](src/org/benf/cfr/reader/util/getopt/GetOptSinkFactory.java)
- [src/org/benf/cfr/reader/util/getopt/MutableOptions.java](src/org/benf/cfr/reader/util/getopt/MutableOptions.java)
- [src/org/benf/cfr/reader/util/getopt/OptionDecoderParam.java](src/org/benf/cfr/reader/util/getopt/OptionDecoderParam.java)
- [src/org/benf/cfr/reader/util/getopt/Options.java](src/org/benf/cfr/reader/util/getopt/Options.java)
- [src/org/benf/cfr/reader/util/getopt/PermittedOptionProvider.java](src/org/benf/cfr/reader/util/getopt/PermittedOptionProvider.java)
- [src/org/benf/cfr/reader/util/output/DumperFactory.java](src/org/benf/cfr/reader/util/output/DumperFactory.java)

</details>



This page documents how to use CFR as a command-line tool, including argument syntax, option specification, and file input handling. For information about building the JAR file, see [Building and Installation](#2.1). For details on available configuration options and their effects, see [Configuration Options](#2.4). For using CFR as a library, see [Programmatic API](#2.3).

## Overview

CFR's command-line interface is implemented through the `Main.main` entry point and uses a custom argument parser (`GetOptParser`) to process both positional file arguments and named configuration options. The basic usage pattern is:

```bash
java -jar cfr.jar <file_or_jar> [method_name] [--option value] [--flag]
```

## Entry Point and Argument Flow

The command-line processing follows a structured pipeline from raw arguments to decompilation execution.

### Command-Line Processing Pipeline

```mermaid
graph TB
    Args["Command-Line Arguments<br/>String[] args"]
    MainEntry["Main.main()<br/>src/org/benf/cfr/reader/Main.java:26"]
    GetOptParser["GetOptParser<br/>parse() method"]
    
    subgraph "Parsing Phase"
        Process["process()<br/>Line 146"]
        BuildOptMap["buildOptTypeMap()<br/>Line 77"]
        ValidateArgs["Validate Arguments<br/>Lines 151-189"]
    end
    
    subgraph "Result"
        Positional["List&lt;String&gt; files<br/>Positional arguments"]
        Options["Options options<br/>Named parameters"]
    end
    
    subgraph "Execution"
        CheckHelp{"help or version?<br/>Lines 43-51"}
        CfrDriver["CfrDriver<br/>Builder pattern"]
        Analyse["analyse(files)<br/>Line 54"]
    end
    
    Args --> MainEntry
    MainEntry --> GetOptParser
    GetOptParser --> Process
    Process --> BuildOptMap
    Process --> ValidateArgs
    ValidateArgs --> Positional
    ValidateArgs --> Options
    
    Positional --> CheckHelp
    Options --> CheckHelp
    CheckHelp -->|yes| ShowHelp["showHelp() or<br/>showVersion()"]
    CheckHelp -->|no| CfrDriver
    CfrDriver --> Analyse
    
    style MainEntry fill:#f9f9f9
    style GetOptParser fill:#f9f9f9
    style CfrDriver fill:#f9f9f9
```

**Sources:** [src/org/benf/cfr/reader/Main.java:26-55](), [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:88-101](), [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:146-192]()

## Positional Arguments (File Specification)

Positional arguments are unqualified parameters that do not start with `--`. CFR requires at least one positional argument specifying the input file or JAR to decompile.

### File Types and Analysis

CFR supports various input types including single classes, JARs, and WAR files. The analysis type is determined during the loading phase.

| File Type | Detection | Handler | Analysis Type |
|-----------|-----------|---------|---------------|
| `.class` | Extension/Content | `Driver.doClass()` | `AnalysisType.CLASS` |
| `.jar` | Extension/Content | `Driver.doJar()` | `AnalysisType.JAR` |
| `.war` | Extension/Content | `Driver.doJar()` | `AnalysisType.WAR` |

**Sources:** [src/org/benf/cfr/reader/Main.java:17-24](), [src/org/benf/cfr/reader/Driver.java:52-114](), [src/org/benf/cfr/reader/util/AnalysisType.java:1-10]()

### Multi-Release JAR Support

CFR handles Multi-Release JARs by inspecting the manifest for the `Multi-Release: true` key [src/org/benf/cfr/reader/state/DCCommonState.java:134-138](). It uses a regex pattern to identify versioned classes within `META-INF/versions/` [src/org/benf/cfr/reader/util/MiscConstants.java:31-33]().

**Sources:** [src/org/benf/cfr/reader/state/DCCommonState.java:134-165](), [src/org/benf/cfr/reader/util/MiscConstants.java:28-33]()

## Named Options Syntax

Named options follow the `--optionname value` pattern. All options are prefixed with double dashes (`--`).

### Option Types

CFR supports two types of named options:

1. **Flags** - Boolean options that don't require a value [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:20]().
2. **Parameters** - Options that require a value and are defined by `ArgumentParam` [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:24-28]().

### Parsing Rules

The argument parser processes options according to these rules [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:151-189]():

| Scenario | Syntax | Behavior |
|----------|--------|----------|
| Flag | `--flagname` | Sets flag to true |
| Parameter with value | `--paramname value` | Sets parameter to value |
| Parameter without value | `--paramname --nextparam` | Uses default value if available |
| Parameter with default | `--paramname` (no next arg) | Uses `getDefaultValue()` |
| Help/version special case | `--help` or `--version` | Empty string value accepted |

### Option Validation

The parser validates options immediately during parsing by invoking the option's decoder function:

```java
// From GetOptParser.java:181-185
try {
    optData.getArgument().getFn().invoke(res.get(name), null, optionsSample);
} catch (Exception e) {
    throw new BadParametersException(e.toString(), optData.getArgument());
}
```

Invalid parameters trigger a `BadParametersException` that includes the valid range description [src/org/benf/cfr/reader/util/getopt/BadParametersException.java:12-17]().

**Sources:** [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:151-189](), [src/org/benf/cfr/reader/util/getopt/BadParametersException.java:1-18]()

## Special Options

### Help Option (`--help`)

The `--help` option can be used in two modes:

1. **General help** - Lists all available options [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:43-75]().
2. **Specific option help** - Shows detailed information about a specific option [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:126-134]().

The help system displays option descriptions, valid ranges, and default values:

```mermaid
graph LR
    HelpArg["--help [optionname]"]
    CheckArg{"optionname<br/>specified?"}
    
    GetAll["getHelp()<br/>All options"]
    GetSpecific["Find matching<br/>ArgumentParam"]
    
    ShowAll["List all options<br/>with short descriptions"]
    ShowDetails["describe()<br/>Full description + range"]
    
    HelpArg --> CheckArg
    CheckArg -->|No| GetAll
    CheckArg -->|Yes| GetSpecific
    
    GetAll --> ShowAll
    GetSpecific --> ShowDetails
    
    style ShowAll fill:#f9f9f9
    style ShowDetails fill:#f9f9f9
```

The help display logic sorts options alphabetically, with `help` itself always appearing last [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:55-62]().

**Sources:** [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:126-142](), [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:43-75]()

### Version Option (`--version`)

The `--version` flag displays CFR version information and exits [src/org/benf/cfr/reader/Main.java:48-51](). This prints the version header without processing any files [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:104]().

**Sources:** [src/org/benf/cfr/reader/Main.java:48-51](), [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:115-117]()

## Argument Parsing Implementation

### GetOptParser Architecture

The `GetOptParser` class implements a two-phase parsing strategy:

```mermaid
graph TB
    subgraph "Phase 1: Type Map Building"
        Provider["PermittedOptionProvider<br/>getFlags() + getArguments()"]
        BuildMap["buildOptTypeMap()<br/>Line 77"]
        OptTypeMap["Map&lt;String, OptData&gt;<br/>Option metadata"]
    end
    
    subgraph "Phase 2: Argument Processing"
        Iterate["Iterate String[] args"]
        CheckPrefix{"Starts with<br/>--?"}
        IsFlag{"OptData<br/>isFlag()?"}
        
        AddPositional["Add to positional list"]
        SetFlag["res.put(name, null)"]
        GetValue["Get next arg as value"]
        ValidateValue["Invoke decoder function"]
        SetParam["res.put(name, value)"]
    end
    
    subgraph "Results"
        PosResult["List&lt;String&gt; positional"]
        NamedResult["Map&lt;String, String&gt; named"]
    end
    
    Provider --> BuildMap
    BuildMap --> OptTypeMap
    OptTypeMap --> Iterate
    
    Iterate --> CheckPrefix
    CheckPrefix -->|No| AddPositional
    CheckPrefix -->|Yes| IsFlag
    
    IsFlag -->|Yes| SetFlag
    IsFlag -->|No| GetValue
    GetValue --> ValidateValue
    ValidateValue --> SetParam
    
    AddPositional --> PosResult
    SetFlag --> NamedResult
    SetParam --> NamedResult
    
    style OptTypeMap fill:#f9f9f9
    style PosResult fill:#f9f9f9
    style NamedResult fill:#f9f9f9
```

**Sources:** [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:77-86](), [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:146-192]()

### OptData Structure

Each option is represented internally as an `OptData` object that encapsulates metadata:

```mermaid
classDiagram
    class OptData {
        -boolean isFlag
        -String name
        -ArgumentParam argument
        +boolean isFlag()
        +String getName()
        +ArgumentParam getArgument()
    }
    
    class ArgumentParam {
        -String name
        -OptionDecoderParam fn
        -String help
        -boolean hidden
        +getName() String
        +getFn() OptionDecoderParam
        +describe() String
        +shortDescribe() String
    }
    
    class OptionDecoderParam {
        <<interface>>
        +invoke(String, ARG, Options) T
        +getRangeDescription() String
        +getDefaultValue() String
    }
    
    OptData --> ArgumentParam
    ArgumentParam --> OptionDecoderParam
```

**Sources:** [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:13-41](), [src/org/benf/cfr/reader/util/getopt/PermittedOptionProvider.java:10-62]()

## Error Handling

### Invalid Arguments

When invalid arguments are encountered, CFR provides informative error messages:

```mermaid
graph TB
    Error["Exception during parsing"]
    Type{"Exception type?"}
    
    UnknownArg["Unknown argument X<br/>IllegalArgumentException"]
    BadParam["BadParametersException<br/>Invalid value for option"]
    MissingFile["Insufficient parameters<br/>No files specified"]
    
    ShowError["getOptParser.showHelp(e)<br/>Line 39"]
    
    Display["Print:<br/>1. CFR header<br/>2. Usage line<br/>3. Error message<br/>4. Help hint"]
    
    Exit["System.exit(1)<br/>Line 40"]
    
    Error --> Type
    Type --> UnknownArg
    Type --> BadParam
    Type --> MissingFile
    
    UnknownArg --> ShowError
    BadParam --> ShowError
    MissingFile --> ShowError
    
    ShowError --> Display
    Display --> Exit
    
    style Display fill:#f9f9f9
```

The error display includes [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:119-124]():
- CFR version header
- Usage pattern: `java -jar CFRJAR.jar class_or_jar_file [method] [options]`
- Specific error message
- Hint to use `--help` for more information

**Sources:** [src/org/benf/cfr/reader/Main.java:38-41](), [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:103-124]()

## From Command Line to Decompilation

### Execution Flow

After successful argument parsing, execution proceeds through these stages:

```mermaid
graph TB
    Parsed["Parsed Arguments<br/>files: List&lt;String&gt;<br/>options: Options"]
    
    Check1{"files.isEmpty()?"}
    Check2{"--help option?"}
    Check3{"--version option?"}
    
    CreateDriver["new CfrDriver.Builder()<br/>.withBuiltOptions(options)<br/>.build()"]
    
    Analyse["cfrDriver.analyse(files)<br/>Line 54"]
    
    subgraph "Driver Logic"
        DoClass["Driver.doClass()<br/>Single class"]
        DoJar["Driver.doJar()<br/>JAR/WAR archive"]
    end
    
    Parsed --> Check1
    Check1 -->|Yes| Error["Error: No files"]
    Check1 -->|No| Check2
    Check2 -->|Yes| ShowHelp
    Check2 -->|No| Check3
    Check3 -->|Yes| ShowVersion
    Check3 -->|No| CreateDriver
    
    CreateDriver --> Analyse
    Analyse --> DoClass
    Analyse --> DoJar
    
    style CreateDriver fill:#f9f9f9
    style DoClass fill:#f9f9f9
    style DoJar fill:#f9f9f9
```

**Sources:** [src/org/benf/cfr/reader/Main.java:26-55](), [src/org/benf/cfr/reader/Driver.java:52-114]()

### Processing Individual Classes vs JARs

The `Driver` class handles files differently based on type:

| Aspect | Class Files (`doClass`) | JAR/WAR Files (`doJar`) |
|--------|------------------------|------------------------|
| Entry Point | `Driver.doClass()` | `Driver.doJar()` |
| Obfuscation | Mapping applied via `MappingFactory` | Mapping applied via `MappingFactory` |
| Inner Classes | Loaded if `DECOMPILE_INNER_CLASSES` set | Handled via `addMissingOuters` |
| Method Filter | Supports `METHODNAME` option | Not typically used for full JARs |

**Sources:** [src/org/benf/cfr/reader/Driver.java:52-112](), [src/org/benf/cfr/reader/Driver.java:114-149]()

## Special Help Behavior

The argument parser includes special handling for `--help` and `--version` to prevent errors when no files are specified:

```java
// From GetOptParser.java:95-98
if (positional.isEmpty() && (named.containsKey(OptionsImpl.HELP.getName()) || 
                              named.containsKey(OptionsImpl.VERSION.getName()))) {
    positional.add("ignoreMe.class");
}
```

This workaround allows users to invoke `--help` or `--version` without triggering the "Insufficient parameters" error [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:95-98]().

**Sources:** [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:88-101]()

---

# Page: Programmatic API

# Programmatic API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/CfrDriverImpl.java](src/org/benf/cfr/reader/CfrDriverImpl.java)
- [src/org/benf/cfr/reader/Driver.java](src/org/benf/cfr/reader/Driver.java)
- [src/org/benf/cfr/reader/Main.java](src/org/benf/cfr/reader/Main.java)
- [src/org/benf/cfr/reader/PluginRunner.java](src/org/benf/cfr/reader/PluginRunner.java)
- [src/org/benf/cfr/reader/api/CfrDriver.java](src/org/benf/cfr/reader/api/CfrDriver.java)
- [src/org/benf/cfr/reader/api/ClassFileSource.java](src/org/benf/cfr/reader/api/ClassFileSource.java)
- [src/org/benf/cfr/reader/api/OutputSinkFactory.java](src/org/benf/cfr/reader/api/OutputSinkFactory.java)
- [src/org/benf/cfr/reader/api/SinkReturns.java](src/org/benf/cfr/reader/api/SinkReturns.java)
- [src/org/benf/cfr/reader/state/ClassFileRelocator.java](src/org/benf/cfr/reader/state/ClassFileRelocator.java)
- [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java](src/org/benf/cfr/reader/state/ClassFileSourceImpl.java)
- [src/org/benf/cfr/reader/state/DCCommonState.java](src/org/benf/cfr/reader/state/DCCommonState.java)
- [src/org/benf/cfr/reader/util/MiscConstants.java](src/org/benf/cfr/reader/util/MiscConstants.java)
- [src/org/benf/cfr/reader/util/getopt/GetOptSinkFactory.java](src/org/benf/cfr/reader/util/getopt/GetOptSinkFactory.java)
- [src/org/benf/cfr/reader/util/getopt/MutableOptions.java](src/org/benf/cfr/reader/util/getopt/MutableOptions.java)
- [src/org/benf/cfr/reader/util/getopt/Options.java](src/org/benf/cfr/reader/util/getopt/Options.java)
- [src/org/benf/cfr/reader/util/output/DumperFactory.java](src/org/benf/cfr/reader/util/output/DumperFactory.java)
- [src/org/benf/cfr/reader/util/output/FileDumper.java](src/org/benf/cfr/reader/util/output/FileDumper.java)
- [src/org/benf/cfr/reader/util/output/InternalDumperFactoryImpl.java](src/org/benf/cfr/reader/util/output/InternalDumperFactoryImpl.java)
- [src/org/benf/cfr/reader/util/output/SinkDumperFactory.java](src/org/benf/cfr/reader/util/output/SinkDumperFactory.java)
- [src/org/benf/cfr/reader/util/output/StdIODumper.java](src/org/benf/cfr/reader/util/output/StdIODumper.java)
- [src/org/benf/cfr/reader/util/output/StringStreamDumper.java](src/org/benf/cfr/reader/util/output/StringStreamDumper.java)

</details>



This page documents how to use CFR as an embedded library within other Java applications, rather than as a command-line tool. It covers the available APIs for decompiling classes and JARs programmatically, customizing output handling, and configuring decompilation options.

For command-line usage, see [Command-Line Usage](#2.2). For configuration options reference, see [Configuration Options](#2.4).

## Overview

CFR provides programmatic access through two main approaches:

1.  **Modern API**: `CfrDriver` class via the builder pattern (Recommended).
2.  **Legacy API**: `PluginRunner` class (Deprecated but still functional).

Both APIs support:
*   Decompiling individual class files.
*   Processing entire JAR files.
*   Custom output stream handling via `OutputSinkFactory` or `DumperFactory`.
*   Runtime configuration via options maps.

The programmatic API uses the same internal pipeline as the command-line interface, routing through `Driver.doClass()` and `Driver.doJar()` for actual decompilation work.

### System Interaction Diagram

Title: API Entry Points and Data Flow
```mermaid
graph TB
    subgraph "Public APIs"
        PluginRunner["PluginRunner<br/>(Deprecated)"]
        CfrDriver["CfrDriver.Builder<br/>(Modern API)"]
    end
    
    subgraph "Internal Entry Points"
        Main["Main.main()"]
        Driver["Driver.doClass()<br/>Driver.doJar()"]
    end
    
    subgraph "State Management"
        DCCommonState["DCCommonState"]
        ClassFileSource["ClassFileSourceImpl"]
        Options["OptionsImpl"]
    end
    
    subgraph "Output Abstraction"
        DumperFactory["DumperFactory"]
        SinkDumperFactory["SinkDumperFactory"]
        InternalDumperFactory["InternalDumperFactoryImpl"]
    end
    
    CfrDriver --> Driver
    PluginRunner --> Driver
    Main --> Driver
    
    Driver --> DCCommonState
    DCCommonState --> ClassFileSource
    DCCommonState --> Options
    
    Driver --> DumperFactory
    DumperFactory --> SinkDumperFactory
    DumperFactory --> InternalDumperFactory
```
Sources: [src/org/benf/cfr/reader/Main.java:53-55](), [src/org/benf/cfr/reader/PluginRunner.java:111-120](), [src/org/benf/cfr/reader/Driver.java:52-114]()

---

## Modern CfrDriver API

The `CfrDriver` is the primary entry point for modern integrations. It uses a `Builder` to configure the environment.

### Usage in Main
The `Main` class demonstrates the standard initialization:
[src/org/benf/cfr/reader/Main.java:53-54]()
```java
CfrDriver cfrDriver = new CfrDriver.Builder().withBuiltOptions(options).build();
cfrDriver.analyse(files);
```

### Output Sinks
For programmatic access to decompiled strings or tokens without writing to disk, CFR uses the `OutputSinkFactory`. 

*   **Sink Types**: Defined in `OutputSinkFactory.SinkType` (JAVA, SUMMARY, PROGRESS, etc.).
*   **Sink Classes**: Defined in `OutputSinkFactory.SinkClass` (STRING, DECOMPILED, TOKEN_STREAM).

The `SinkDumperFactory` bridges the internal `Dumper` system to these external sinks.
Sources: [src/org/benf/cfr/reader/util/output/SinkDumperFactory.java:44-50](), [src/org/benf/cfr/reader/api/OutputSinkFactory.java:1-50]()

---

## Legacy PluginRunner API (Deprecated)

The `PluginRunner` class provides a simple programmatic interface, though it is marked `@Deprecated`. It remains functional for backward compatibility.

### Basic Instantiation
The `PluginRunner` constructor accepts an options map and optional custom `ClassFileSource`:

| Constructor | Parameters | Description |
| :--- | :--- | :--- |
| `PluginRunner()` | None | Uses default options and classpath-based class loading [src/org/benf/cfr/reader/PluginRunner.java:28-30]() |
| `PluginRunner(Map<String, String>)` | options | Custom options map (keys match `OptionsImpl` constants) [src/org/benf/cfr/reader/PluginRunner.java:32-34]() |
| `PluginRunner(Map<String, String>, ClassFileSource)` | options, source | Full customization including bytecode source [src/org/benf/cfr/reader/PluginRunner.java:36-38]() |

### Decompiling Individual Classes
The `getDecompilationFor()` method decompiles a single class file and returns the result as a string:

[src/org/benf/cfr/reader/PluginRunner.java:111-120]()
```java
public String getDecompilationFor(String classFilePath) {
    try {
        StringBuilder output = new StringBuilder();
        DumperFactory dumperFactory = new PluginDumperFactory(output, dcCommonState.getOptions());
        Main.doClass(dcCommonState, classFilePath, false, dumperFactory);
        return output.toString();
    } catch (Exception e) {
        return e.toString();
    }
}
```

### Processing JAR Files
The `addJarPath()` method loads JAR contents into the state and returns discovered class names:
[src/org/benf/cfr/reader/PluginRunner.java:52-64]()
1.  Calls `dcCommonState.explicitlyLoadJar(jarPath, AnalysisType.JAR)`.
2.  Maps the resulting `JavaTypeInstance` list to raw names.

Sources: [src/org/benf/cfr/reader/PluginRunner.java:44-64](), [src/org/benf/cfr/reader/state/DCCommonState.java:140-152]()

---

## Custom Output Handling

CFR's output system is abstracted through the `DumperFactory` interface.

### DumperFactory Implementations
| Implementation | Purpose |
| :--- | :--- |
| `InternalDumperFactoryImpl` | Standard implementation for CLI/File output. Handles `OUTPUT_DIR` and `OUTPUT_PATH` options [src/org/benf/cfr/reader/util/output/InternalDumperFactoryImpl.java:68-82](). |
| `SinkDumperFactory` | Routes output to user-provided `OutputSinkFactory` [src/org/benf/cfr/reader/util/output/SinkDumperFactory.java:20-30](). |
| `PluginDumperFactory` | Private implementation in `PluginRunner` that captures output to a `StringBuilder` [src/org/benf/cfr/reader/PluginRunner.java:66-75](). |

### Custom Dumper Logic
To implement custom output, one must provide a `Dumper` via `getNewTopLevelDumper`. 
[src/org/benf/cfr/reader/util/output/DumperFactory.java:12-12]()
```java
Dumper getNewTopLevelDumper(JavaTypeInstance classType, SummaryDumper summaryDumper, TypeUsageInformation typeUsageInformation, IllegalIdentifierDump illegalIdentifierDump);
```

Title: Output Generation Hierarchy
```mermaid
classDiagram
    class DumperFactory {
        <<interface>>
        +getNewTopLevelDumper()
        +getSummaryDumper()
        +getProgressDumper()
    }
    class InternalDumperFactoryImpl {
        -Options options
        +getNewTopLevelDumper()
    }
    class SinkDumperFactory {
        -OutputSinkFactory sinkFactory
        +getNewTopLevelDumper()
    }
    class FileDumper {
        -BufferedWriter writer
        +write(String s)
    }
    class StringStreamDumper {
        -StringBuilder outBuffer
        +write(String s)
    }

    DumperFactory <|.. InternalDumperFactoryImpl
    DumperFactory <|.. SinkDumperFactory
    InternalDumperFactoryImpl ..> FileDumper : creates
    SinkDumperFactory ..> StringStreamDumper : creates
```
Sources: [src/org/benf/cfr/reader/util/output/InternalDumperFactoryImpl.java:23-41](), [src/org/benf/cfr/reader/util/output/SinkDumperFactory.java:20-30](), [src/org/benf/cfr/reader/util/output/FileDumper.java:14-22]()

---

## Custom ClassFileSource

The `ClassFileSource` interface (and `ClassFileSource2`) allows overriding how CFR retrieves bytecode.

### Default Implementation: ClassFileSourceImpl
The `ClassFileSourceImpl` handles:
*   **File System**: Direct access to `.class` files [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java:110-113]().
*   **JAR/WAR**: Extraction from zip files, including `WEB-INF/classes/` handling for WARs [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java:114-122]().
*   **JRT**: Java Runtime (jrt:/) protocol for module-based runtimes [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java:179-180]().

### Implementing Custom Sourcing
By implementing `ClassFileSource`, you can provide bytecode from memory or a database:
[src/org/benf/cfr/reader/api/ClassFileSource.java:73-73]()
```java
Pair<byte[], String> getClassFileContent(final String path) throws IOException;
```

Title: Class Loading Logic in ClassFileSourceImpl
```mermaid
graph TD
    Start["getClassFileContent(path)"] --> CheckCache["Check classPathFiles map"]
    CheckCache --> IsInJar{In JAR?}
    IsInJar -- Yes --> ZipAccess["ZipFile.getEntry(path)"]
    IsInJar -- No --> FileAccess["new File(path)"]
    FileAccess --> Exists{Exists?}
    Exists -- No --> JRT["getInternalContent() (JRT)"]
    Exists -- Yes --> ReadBytes["getBytesFromFile()"]
    ZipAccess --> ReadBytes
    JRT --> ReadBytes
    ReadBytes --> End["Return Pair<byte[], String>"]
```
Sources: [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java:88-132](), [src/org/benf/cfr/reader/api/ClassFileSource.java:22-73]()

---

## State Management: DCCommonState

`DCCommonState` is the central repository for the decompiler's session.

*   **Initialization**: Requires `Options` and `ClassFileSource2` [src/org/benf/cfr/reader/state/DCCommonState.java:45-47]().
*   **Class Cache**: Uses a lazy map to load classes on demand via `loadClassFileAtPath` [src/org/benf/cfr/reader/state/DCCommonState.java:49-54]().
*   **Relocation**: Updates the source with relative path details during analysis [src/org/benf/cfr/reader/state/DCCommonState.java:102-104]().

### Multi-Release JAR Support
`DCCommonState` detects multi-release JARs via the `Multi-Release` manifest attribute [src/org/benf/cfr/reader/state/DCCommonState.java:134-138]() and processes versioned classes using the `MULTI_RELEASE_PATH_PATTERN` [src/org/benf/cfr/reader/state/DCCommonState.java:157-160]().

Sources: [src/org/benf/cfr/reader/state/DCCommonState.java:33-59](), [src/org/benf/cfr/reader/util/MiscConstants.java:29-33]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java](src/org/benf/cfr/reader/bytecode/CodeAnalyser.java)
- [src/org/benf/cfr/reader/bytecode/RecoveryOption.java](src/org/benf/cfr/reader/bytecode/RecoveryOption.java)
- [src/org/benf/cfr/reader/bytecode/RecoveryOptions.java](src/org/benf/cfr/reader/bytecode/RecoveryOptions.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/JoinBlocks.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/JoinBlocks.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SynchronizedRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SynchronizedRewriter.java)
- [src/org/benf/cfr/reader/entities/exceptions/BasicExceptions.java](src/org/benf/cfr/reader/entities/exceptions/BasicExceptions.java)
- [src/org/benf/cfr/reader/entities/exceptions/ExceptionCheck.java](src/org/benf/cfr/reader/entities/exceptions/ExceptionCheck.java)
- [src/org/benf/cfr/reader/entities/exceptions/ExceptionCheckImpl.java](src/org/benf/cfr/reader/entities/exceptions/ExceptionCheckImpl.java)
- [src/org/benf/cfr/reader/entities/exceptions/ExceptionCheckSimple.java](src/org/benf/cfr/reader/entities/exceptions/ExceptionCheckSimple.java)
- [src/org/benf/cfr/reader/util/DecompilerComment.java](src/org/benf/cfr/reader/util/DecompilerComment.java)
- [src/org/benf/cfr/reader/util/DecompilerComments.java](src/org/benf/cfr/reader/util/DecompilerComments.java)
- [src/org/benf/cfr/reader/util/functors/TrinaryFunction.java](src/org/benf/cfr/reader/util/functors/TrinaryFunction.java)
- [src/org/benf/cfr/reader/util/getopt/BadParametersException.java](src/org/benf/cfr/reader/util/getopt/BadParametersException.java)
- [src/org/benf/cfr/reader/util/getopt/GetOptParser.java](src/org/benf/cfr/reader/util/getopt/GetOptParser.java)
- [src/org/benf/cfr/reader/util/getopt/OptionDecoderParam.java](src/org/benf/cfr/reader/util/getopt/OptionDecoderParam.java)
- [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java](src/org/benf/cfr/reader/util/getopt/OptionsImpl.java)
- [src/org/benf/cfr/reader/util/getopt/PermittedOptionProvider.java](src/org/benf/cfr/reader/util/getopt/PermittedOptionProvider.java)

</details>



## Purpose and Scope

This document provides a comprehensive reference for CFR's configuration options, which control decompilation behavior, output formatting, and recovery strategies. Configuration options can be specified via command-line arguments or programmatically through the API (see [Programmatic API]() for API usage). For information about how the analysis pipeline uses these options, see [Bytecode Analysis Pipeline]().

CFR provides over 100 configuration options that control various aspects of decompilation, from basic output formatting to sophisticated recovery strategies used when normal decompilation fails.

---

## Configuration System Architecture

The configuration system is built around the `Options` interface and its primary implementation, `OptionsImpl`. Options are parsed from strings (CLI) or maps (API) into strongly-typed values using a suite of decoders.

### Code-to-System Mapping

| System Concept | Code Entity | File Reference |
|:---|:---|:---|
| **Option Storage** | `OptionsImpl` | [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java:15-16]() |
| **Option Definition** | `ArgumentParam<X, InputType>` | [src/org/benf/cfr/reader/util/getopt/PermittedOptionProvider.java:10-12]() |
| **Parsing Logic** | `GetOptParser` | [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:11-12]() |
| **Validation/Decoding** | `OptionDecoderParam<X, InputType>` | [src/org/benf/cfr/reader/util/getopt/PermittedOptionProvider.java:12-12]() |
| **Recovery Logic** | `RecoveryOptions` | [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:99-161]() |

### Configuration Data Flow

The following diagram illustrates how configuration flows from input sources into the analysis engine.

**Configuration Flow Diagram**
```mermaid
graph TB
    subgraph "Input Sources"
        CLI["Command Line Args<br/>String[]"]
        API["Programmatic API<br/>Map&lt;String, String&gt;"]
    end
    
    subgraph "Parsing Layer"
        GetOptParser["GetOptParser.parse()"]
        OptData["OptData (Metadata)"]
    end
    
    subgraph "Options Storage"
        OptionsImpl["OptionsImpl<br/>Map&lt;String, String&gt; opts"]
    end
    
    subgraph "Analysis Engine"
        CodeAnalyser["CodeAnalyser"]
        RecoveryOptions["RecoveryOptions<br/>10 Progressive Passes"]
    end
    
    CLI --> GetOptParser
    API --> OptionsImpl
    GetOptParser --> OptionsImpl
    OptionsImpl --> CodeAnalyser
    
    CodeAnalyser --> RecoveryOptions
    RecoveryOptions -. "MutableOptions.override()" .-> OptionsImpl
    
    style OptionsImpl fill:#ffffff
    style CodeAnalyser fill:#ffffff
```
**Sources:** [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:88-101](), [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java:15-17](), [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:99-161]()

---

## Option Type System

CFR uses a strongly-typed option system with validation and default value logic. Each option is declared as an `ArgumentParam` with a specific decoder.

### Core Decoder Types

| Decoder Class | Target Type | Behavior |
|:---|:---|:---|
| `DefaultingBooleanDecoder` | `Boolean` | Handles true/false with a fixed default. [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java:87-107]() |
| `DefaultingIntDecoder` | `Integer` | Parses non-negative integers. [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java:18-42]() |
| `VersionSpecificDefaulter` | `Boolean` | Default depends on the class file version. [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java:189-205]() |
| `OptionDecoder<Troolean>` | `Troolean` | Handles `TRUE`, `FALSE`, and `NEITHER`. [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java:69-85]() |

### Troolean Type
The `Troolean` type is unique to CFR and represents three states:
- `TRUE`: Explicitly enabled.
- `FALSE`: Explicitly disabled.
- `NEITHER`: Not set (allows system defaults or recovery overrides).

**Sources:** [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java:69-85](), [src/org/benf/cfr/reader/util/Troolean.java]()

---

## Recovery and Error Handling

When normal decompilation fails, the `CodeAnalyser` utilizes a series of `RecoveryOptions` to attempt alternative analysis paths. There are 10 progressive recovery strategies defined as static constants in `CodeAnalyser`.

### Recovery Strategy Hierarchy

**Recovery Pass Diagram**
```mermaid
graph TD
    Start["Initial Analysis"]
    R0["recover0<br/>Type Clashes / Iterator Hints"]
    R0a["recover0a<br/>+ Cond Propagate"]
    RPre1["recoverPre1<br/>+ Force Topsort / Lenient"]
    R1["recover1<br/>+ Topsort No Pull"]
    R2["recover2<br/>+ Aggressive Exceptions"]
    RExAgg["recoverExAgg<br/>+ Aggressive Exception Agg"]
    R3["recover3<br/>+ Comment Monitors"]
    R3a["recover3a<br/>+ Do-Loop Extension"]
    RIgnore["recoverIgnoreExceptions<br/>Drop Exceptions (Unsafe)"]
    RMal["recoverMalformed2a<br/>Malformed Switches"]

    Start -->|Failure| R0
    R0 -->|Failure| R0a
    R0a -->|Failure| RPre1
    RPre1 -->|Failure| R1
    R1 -->|Failure| R2
    R2 -->|Failure| RExAgg
    RExAgg -->|Failure| R3
    R3 -->|Failure| R3a
    R3a -->|Failure| RIgnore
    RIgnore -->|Failure| RMal
```
**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:99-161]()

### Key Recovery Options

| Option Constant | Description | Implementation |
|:---|:---|:---|
| `RECOVER_TYPECLASHES` | Attempts to resolve Liveness Clashes in local variables. | [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java:433-433]() |
| `FORCE_TOPSORT` | Forces topological sorting of basic blocks when structure is lost. | [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java:393-393]() |
| `FORCE_AGGRESSIVE_EXCEPTION_AGG` | Combines exception handlers even if they aren't perfectly isomorphic. | [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java:422-422]() |
| `DROP_EXCEPTIONS` | Last resort: removes exception handling entirely to allow structure. | [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java:427-427]() |

---

## Output Control and Comments

CFR can be configured to include metadata and warnings in the generated source code using `DecompilerComment` objects.

### Decompiler Comments Logic
Comments are added to the `DecompilerComments` collection during analysis when specific recovery options are triggered or anomalies are detected.

| Comment Constant | Trigger Condition |
|:---|:---|
| `AGGRESSIVE_TOPOLOGICAL_SORT` | Triggered when `FORCE_TOPSORT` is applied. |
| `PRUNE_EXCEPTIONS` | Triggered when `FORCE_PRUNE_EXCEPTIONS` is applied. |
| `LOOSE_CATCH_BLOCK` | Detected by `LooseCatchChecker` during Op04 analysis. |
| `TYPE_CLASHES` | Triggered when `RECOVER_TYPECLASHES` fails to resolve. |

**Sources:** [src/org/benf/cfr/reader/util/DecompilerComment.java:10-46](), [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:108-154](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/checker/LooseCatchChecker.java:1-45]()

---

## Implementation Details: Option Parsing

The `GetOptParser` handles the transition from raw command line arguments to the `Options` object.

### Parsing Logic
1. **Build Map**: `buildOptTypeMap` creates a mapping from string names to `OptData` objects. [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:77-86]()
2. **Process Arguments**: Iterates through `String[]`, identifying flags (prefixed with `--`) and their associated values. [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:146-192]()
3. **Validation**: Calls the `OptionDecoderParam.invoke` method to ensure the provided string matches the expected type (e.g., `Integer`, `Boolean`, `ClassFileVersion`). [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:182-182]()
4. **Sink Creation**: The `GetOptSinkFactory` produces the final configuration object (usually `OptionsImpl`). [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:99-99]()

### Error Handling
If a parameter is invalid, a `BadParametersException` is thrown, which includes the valid range description provided by the decoder. [src/org/benf/cfr/reader/util/getopt/BadParametersException.java:12-17]()

**Sources:** [src/org/benf/cfr/reader/util/getopt/GetOptParser.java:88-192](), [src/org/benf/cfr/reader/util/getopt/BadParametersException.java:1-18]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/Driver.java](src/org/benf/cfr/reader/Driver.java)
- [src/org/benf/cfr/reader/Main.java](src/org/benf/cfr/reader/Main.java)
- [src/org/benf/cfr/reader/PluginRunner.java](src/org/benf/cfr/reader/PluginRunner.java)
- [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java](src/org/benf/cfr/reader/bytecode/CodeAnalyser.java)
- [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java](src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java](src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java)
- [src/org/benf/cfr/reader/entities/ClassFile.java](src/org/benf/cfr/reader/entities/ClassFile.java)
- [src/org/benf/cfr/reader/entities/Method.java](src/org/benf/cfr/reader/entities/Method.java)
- [src/org/benf/cfr/reader/state/ClassFileRelocator.java](src/org/benf/cfr/reader/state/ClassFileRelocator.java)
- [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java](src/org/benf/cfr/reader/state/ClassFileSourceImpl.java)
- [src/org/benf/cfr/reader/state/DCCommonState.java](src/org/benf/cfr/reader/state/DCCommonState.java)
- [src/org/benf/cfr/reader/util/DecompilerComment.java](src/org/benf/cfr/reader/util/DecompilerComment.java)
- [src/org/benf/cfr/reader/util/DecompilerComments.java](src/org/benf/cfr/reader/util/DecompilerComments.java)
- [src/org/benf/cfr/reader/util/MiscConstants.java](src/org/benf/cfr/reader/util/MiscConstants.java)
- [src/org/benf/cfr/reader/util/getopt/GetOptSinkFactory.java](src/org/benf/cfr/reader/util/getopt/GetOptSinkFactory.java)
- [src/org/benf/cfr/reader/util/getopt/MutableOptions.java](src/org/benf/cfr/reader/util/getopt/MutableOptions.java)
- [src/org/benf/cfr/reader/util/getopt/Options.java](src/org/benf/cfr/reader/util/getopt/Options.java)
- [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java](src/org/benf/cfr/reader/util/getopt/OptionsImpl.java)
- [src/org/benf/cfr/reader/util/output/DumperFactory.java](src/org/benf/cfr/reader/util/output/DumperFactory.java)

</details>





## Purpose and Scope

This document provides a high-level architectural overview of CFR (Class File Reader), a Java decompiler. It explains the major system components, their responsibilities, and how they interact to transform Java bytecode into readable Java source code. The architecture follows a classic compiler design with distinct phases: **loading**, **analysis**, **transformation**, and **code generation**.

For detailed information about specific subsystems:
- For the major subsystems and their roles, see [System Components](#3.1)
- For the end-to-end data flow and intermediate representations, see [Data Flow and Pipeline](#3.2)
- For the fundamental base classes and interfaces, see [Key Abstractions](#3.3)

---

## System Overview

CFR's architecture centers around a multi-stage transformation pipeline that progressively refines bytecode into structured Java code. The system is designed to be **recoverable** at each stage—if analysis fails, it attempts up to 10 different recovery strategies with progressively more aggressive options.

### System Component Diagram

```mermaid
graph TB
    subgraph "Entry Layer"
        Main["Main.main<br/>(CLI Entry)"]
        Plugin["PluginRunner<br/>(Programmatic API)"]
        GetOpt["GetOptParser"]
        Options["OptionsImpl"]
    end
    
    subgraph "State Management"
        Driver["Driver<br/>doClass/doJar"]
        DCState["DCCommonState"]
        ClassSource["ClassFileSourceImpl"]
        ClassCache["ClassCache"]
    end
    
    subgraph "Core Entity Layer"
        ClassFile["ClassFile"]
        Method["Method"]
        Field["ClassFileField"]
    end
    
    subgraph "Analysis Pipeline"
        CodeAnalyser["CodeAnalyser<br/>(Pipeline Orchestrator)"]
        Op01["Op01WithProcessedDataAndByteJumps<br/>(Raw Graph)"]
        Op02["Op02WithProcessedDataAndRefs<br/>(Stack Analysis)"]
        Op03["Op03SimpleStatement<br/>(SSA/Control Flow)"]
        Op04["Op04StructuredStatement<br/>(AST/Structure)"]
    end
    
    subgraph "Output Layer"
        Dumper["ClassFileDumper"]
        Factory["DumperFactory"]
    end
    
    Main --> GetOpt
    Plugin --> Options
    GetOpt --> Options
    Main --> Driver
    Plugin --> Driver
    
    Driver --> DCState
    DCState --> ClassSource
    DCState --> ClassCache
    
    ClassSource --> ClassFile
    ClassFile --> Method
    ClassFile --> Field
    
    Method --> CodeAnalyser
    
    CodeAnalyser --> Op01
    Op01 --> Op02
    Op02 --> Op03
    Op03 --> Op04
    
    Op04 --> Dumper
    Dumper --> Factory
```

**Sources:** [src/org/benf/cfr/reader/Main.java:26-56](), [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:81-97](), [src/org/benf/cfr/reader/entities/ClassFile.java:91-110]()

---

## Entry Points and Configuration

CFR provides two primary entry points for decompilation:

### Command-Line Interface

The `Main` class provides the CLI entry point. It uses `GetOptParser` to parse command-line arguments into an `Options` instance, then delegates to `Driver` for processing [src/org/benf/cfr/reader/Main.java:26-56]().

### Programmatic API

The `PluginRunner` class provides a programmatic API for embedding CFR in other applications. It allows passing options as a map and handles the interaction with the `CfrDriver` [src/org/benf/cfr/reader/Main.java:53-54]().

### Configuration System

Configuration is managed through `OptionsImpl`, which defines the available flags and their default values [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java:15-16](). Options control everything from output formatting to recovery strategies, such as `RECOVER_TYPECLASHES` or `SUGAR_ASSERTS` [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:99-103]().

---

## Class Loading and State Management

### DCCommonState: Central State Container

`DCCommonState` serves as the central coordinator for decompilation state. It manages the `ClassCache`, the `Options` instance, and the global analysis state [src/org/benf/cfr/reader/Main.java:5-9]().

### ClassFile Entity

The `ClassFile` class represents a parsed class file. It holds the `ConstantPool`, fields, methods, and attributes [src/org/benf/cfr/reader/entities/ClassFile.java:101-112](). It acts as the container for all metadata recovered from the bytecode before and during analysis.

**Sources:** [src/org/benf/cfr/reader/entities/ClassFile.java:91-121](), [src/org/benf/cfr/reader/entities/Method.java:90-104]()

---

## Core Analysis Pipeline

The **most critical system** in CFR is the bytecode transformation pipeline orchestrated by `CodeAnalyser` [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:81](). It transforms bytecode through four intermediate representations (IR):

### Pipeline Architecture

```mermaid
graph TB
    subgraph "Input"
        Bytecode["AttributeCode<br/>(Raw Bytecode)"]
    end
    
    subgraph "Stage 1: Op01"
        Op01["Op01WithProcessedDataAndByteJumps<br/>(JVMInstr + Offsets)"]
    end
    
    subgraph "Stage 2: Op02"
        Op02["Op02WithProcessedDataAndRefs"]
        Stack["StackSim<br/>(Stack Simulation)"]
        Except["ExceptionAggregator"]
    end
    
    subgraph "Stage 3: Op03"
        Op03["Op03SimpleStatement"]
        SSA["SSAIdentifiers"]
        Rewriters["Op03Rewriters<br/>(Loop/Switch/Cond)"]
    end
    
    subgraph "Stage 4: Op04"
        Op04["Op04StructuredStatement"]
        AST["StructuredStatement<br/>(Block/If/While)"]
    end
    
    Bytecode --> Op01
    Op01 --> Op02
    Op02 --> Stack
    Op02 --> Except
    Op02 --> Op03
    Op03 --> SSA
    Op03 --> Rewriters
    Rewriters --> Op04
    Op04 --> AST
```

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:6-10](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:21-24]()

### Recovery System

When analysis fails, `CodeAnalyser` uses a sophisticated recovery system with multiple `RecoveryOptions` [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:99-110](). If a stage throws a `ConfusedCFRException`, the decompiler rolls back and tries again with more aggressive settings, often adding `DecompilerComment` warnings to the output [src/org/benf/cfr/reader/util/DecompilerComment.java:10-47]().

---

## Type System

CFR implements a sophisticated type system centered around `JavaTypeInstance`. It supports primitives (`RawJavaType`), reference types, and complex generics [src/org/benf/cfr/reader/entities/ClassFile.java:16-20]().

### Type Resolution

Types are often inferred using `InferredJavaType`. The system handles type clashes and generic binding through components like `GenericTypeBinder` [src/org/benf/cfr/reader/entities/ClassFile.java:14]().

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java:68-73](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:25-26]()

---

## Data Flow Summary

The following diagram maps the transition from raw bytecode to structured Java code, associating internal system names with their code entities.

```mermaid
graph LR
    subgraph "Bytecode Space"
        BC["raw bytes"]
        CP["ConstantPool"]
        Instr["JVMInstr"]
    end

    subgraph "OpGraph Space"
        O1["Op01WithProcessedDataAndByteJumps"]
        O2["Op02WithProcessedDataAndRefs"]
        O3["Op03SimpleStatement"]
    end

    subgraph "Structured Space"
        O4["Op04StructuredStatement"]
        SS["StructuredStatement"]
        DUMP["Dumper"]
    end

    BC -->|ContiguousEntityFactory| CP
    CP -->|Op01 Factory| O1
    O1 -->|Stack Analysis| O2
    O2 -->|SSA Assignment| O3
    O3 -->|Control Flow Structuring| O4
    O4 -->|AST Transformation| SS
    SS -->|ClassFileDumper| DUMP
```

**Sources:** [src/org/benf/cfr/reader/entities/ClassFile.java:93-101](), [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:87-93](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:75-82]()

For details, see [Data Flow and Pipeline](#3.2).

---

# Page: System Components

# System Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/Driver.java](src/org/benf/cfr/reader/Driver.java)
- [src/org/benf/cfr/reader/Main.java](src/org/benf/cfr/reader/Main.java)
- [src/org/benf/cfr/reader/PluginRunner.java](src/org/benf/cfr/reader/PluginRunner.java)
- [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java](src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java](src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java)
- [src/org/benf/cfr/reader/entities/ClassFile.java](src/org/benf/cfr/reader/entities/ClassFile.java)
- [src/org/benf/cfr/reader/entities/Method.java](src/org/benf/cfr/reader/entities/Method.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java](src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumper.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumper.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnnotation.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnnotation.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperRecord.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperRecord.java)
- [src/org/benf/cfr/reader/state/ClassFileRelocator.java](src/org/benf/cfr/reader/state/ClassFileRelocator.java)
- [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java](src/org/benf/cfr/reader/state/ClassFileSourceImpl.java)
- [src/org/benf/cfr/reader/state/DCCommonState.java](src/org/benf/cfr/reader/state/DCCommonState.java)
- [src/org/benf/cfr/reader/util/MiscConstants.java](src/org/benf/cfr/reader/util/MiscConstants.java)
- [src/org/benf/cfr/reader/util/getopt/GetOptSinkFactory.java](src/org/benf/cfr/reader/util/getopt/GetOptSinkFactory.java)
- [src/org/benf/cfr/reader/util/getopt/MutableOptions.java](src/org/benf/cfr/reader/util/getopt/MutableOptions.java)
- [src/org/benf/cfr/reader/util/getopt/Options.java](src/org/benf/cfr/reader/util/getopt/Options.java)
- [src/org/benf/cfr/reader/util/output/DumperFactory.java](src/org/benf/cfr/reader/util/output/DumperFactory.java)

</details>



## Purpose and Scope

This page provides an overview of CFR's major subsystems and how they interact to transform Java bytecode into readable source code. CFR follows a multi-stage transformation architecture where raw bytecode is progressively lifted into structured Java representations. The system is designed to handle modern Java features (Generics, Enums, Records, Sealed Classes) while providing a robust recovery system for obfuscated or malformed code.

For detailed information about specific subsystems:
- For the bytecode transformation pipeline (Op01→Op02→Op03→Op04), see [Bytecode Analysis Pipeline](#4)
- For type system internals, see [Type System](#6)
- For control flow analysis algorithms, see [Control Flow Analysis](#7)
- For output generation, see [Output Generation](#9)

## System Architecture Overview

CFR is organized into six major subsystems that work together to decompile Java class files:

```mermaid
graph TB
    subgraph "1. Entry Points"
        Main["Main.main"]
        CfrDriver["CfrDriver"]
        GetOptParser["GetOptParser"]
        OptionsImpl["OptionsImpl"]
    end
    
    subgraph "2. State Management"
        Driver["Driver"]
        DCCommonState["DCCommonState"]
        ClassFileSourceImpl["ClassFileSourceImpl"]
        ClassCache["ClassCache"]
    end
    
    subgraph "3. Analysis Pipeline"
        CodeAnalyser["CodeAnalyser"]
        Op01["Op01WithProcessedDataAndByteJumps"]
        Op02["Op02WithProcessedDataAndRefs"]
        Op03["Op03SimpleStatement"]
        Op04["Op04StructuredStatement"]
    end
    
    subgraph "4. Type System"
        JavaTypeInstance["JavaTypeInstance"]
        InferredJavaType["InferredJavaType"]
        GenericTypeBinder["GenericTypeBinder"]
        BindingSuperContainer["BindingSuperContainer"]
    end
    
    subgraph "5. Control Flow"
        LoopIdentifier["LoopIdentifier"]
        SwitchReplacer["SwitchReplacer"]
        ConditionalRewriter["ConditionalRewriter"]
        CodeAnalyserWholeClass["CodeAnalyserWholeClass"]
    end
    
    subgraph "6. Output Generation"
        ClassFileDumper["ClassFileDumper"]
        DumperFactory["DumperFactory"]
        TypeUsageCollector["TypeUsageCollector"]
    end
    
    Main --> GetOptParser
    Main --> CfrDriver
    CfrDriver --> Driver
    GetOptParser --> OptionsImpl
    
    Driver --> DCCommonState
    DCCommonState --> ClassFileSourceImpl
    DCCommonState --> ClassCache
    
    Driver --> CodeAnalyser
    CodeAnalyser --> Op01
    Op01 --> Op02
    Op02 --> Op03
    Op03 --> Op04
    
    Op02 --> InferredJavaType
    Op03 --> GenericTypeBinder
    ClassCache --> JavaTypeInstance
    JavaTypeInstance --> BindingSuperContainer
    
    Op04 --> CodeAnalyserWholeClass
    CodeAnalyserWholeClass --> ClassFileDumper
    ClassFileDumper --> DumperFactory
    ClassFileDumper --> TypeUsageCollector
```

**Sources:** [src/org/benf/cfr/reader/Main.java:26-55](), [src/org/benf/cfr/reader/entities/ClassFile.java:122-132](), [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:35-95]()

## Entry Points and Configuration

CFR provides two primary entry points for users:

| Entry Point | Purpose | Primary Use Case |
|-------------|---------|------------------|
| `Main.main` | Command-line interface | Standalone decompilation from terminal |
| `CfrDriver` | Programmatic API | Embedding CFR in other Java applications |

Both entry points converge on the same internal flow through `Driver`, which orchestrates the decompilation process using a `DCCommonState`.

### Configuration System

Configuration is managed through `OptionsImpl`, which defines all available options as static fields. Arguments are parsed via `GetOptParser` into an `Options` object.

```mermaid
graph LR
    GetOptParser["GetOptParser"]
    OptionsImpl["OptionsImpl"]
    Options["Options interface"]
    
    GetOptParser -->|"parse(args)"| OptionsImpl
    OptionsImpl -.implements.-> Options
    
    Main["Main.main"] --> GetOptParser
    CfrDriver["CfrDriver"] --> Options
    
    Driver["Driver"] --> Options
    ClassFile["ClassFile"] --> Options
```

Key configuration categories defined in `OptionsImpl`:
- **Sugar options**: `ENUM_SUGAR` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:49](), `SUGAR_ASSERTS` [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:57]()
- **Analysis control**: `REMOVE_BAD_GENERICS` [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:53](), `LIFT_CONSTRUCTOR_INIT` [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:63]()
- **Output control**: `SHOW_CFR_VERSION` [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:58](), `HIDE_LANG_IMPORTS` [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:150]()

**Sources:** [src/org/benf/cfr/reader/Main.java:26-55](), [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:40-95](), [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:54-61]()

## State Management and Class Loading

The `DCCommonState` object is the central state container. It manages class lookup, caching, and global analysis state.

### Class Loading Flow

`ClassFileSourceImpl` handles the retrieval of raw bytes for class files. It supports various archive formats and modern Java filesystem structures:

- **JAR/WAR files**: Handles standard JARs and WAR files (using `WEB-INF/classes/` prefix) [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java:114-122]().
- **Multi-release JARs**: Supports version-specific class lookup under `META-INF/versions/` [src/org/benf/cfr/reader/util/MiscConstants.java:31-33]().
- **JRT Filesystem**: Supports Java 9+ internal classes via the `jrt:` protocol [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java:42-51]().
- **Case Insensitivity**: Uses `ClassRenamer` to handle original vs. renamed paths [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java:80-85]().

**Sources:** [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java:88-132](), [src/org/benf/cfr/reader/util/MiscConstants.java:28-34]()

## Core Analysis Pipeline

The analysis pipeline transforms raw bytecode into structured code. The process is divided into four main "Op" stages:

| Stage | Key Data Structure | Primary Purpose |
|-------|-------------------|-----------------|
| **Op01** | `Op01WithProcessedDataAndByteJumps` | Initial parsing of raw JVM instructions. |
| **Op02** | `Op02WithProcessedDataAndRefs` | Stack simulation, exception group identification, and SSA identifier assignment [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:58-85](). |
| **Op03** | `Op03SimpleStatement` | Conversion to high-level statements and control flow graph (CFG) simplification. |
| **Op04** | `Op04StructuredStatement` | Final structured representation used for code generation [src/org/benf/cfr/reader/entities/ClassFile.java:4](). |

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:1-110](), [src/org/benf/cfr/reader/entities/ClassFile.java:3-10]()

## Type System Infrastructure

CFR uses a sophisticated type system to represent Java's complex type hierarchy and generics.

### Key Type System Classes

- **`JavaTypeInstance`**: The root interface for all type representations [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java]().
- **`RawJavaType`**: Represents primitive types (int, long, etc.) [src/org/benf/cfr/reader/entities/ClassFile.java:20]().
- **`JavaRefTypeInstance`**: Represents class and interface types [src/org/benf/cfr/reader/entities/ClassFile.java:17]().
- **`MethodPrototype`**: Manages method signatures, including parameter types, return types, and generic formal parameters [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java:36-84]().
- **`InferredJavaType`**: Used during analysis to track and reconcile types of variables and expressions [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:26]().

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java:63-84](), [src/org/benf/cfr/reader/entities/ClassFile.java:10-23]()

## Whole Class Analysis

After individual methods are analyzed, `CodeAnalyserWholeClass` performs passes that require class-wide context:

1. **Enum Desugaring**: `EnumClassRewriter` identifies enum fields and removes synthetic `values()` and `valueOf()` methods [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:112-124]().
2. **Boilerplate Removal**: Removes redundant `super()` calls and synthetic constructor arguments [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:109-116]().
3. **Inner Class Processing**: Fixes synthetic outer references (`this$0`) and inlines synthetic accessors [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:76-82]().
4. **Record Resugaring**: Transforms record-related bytecode back into `record` declarations [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:84-86]().

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:39-95](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:45-60]()

## Output Generation System

The output system uses a strategy pattern via `ClassFileDumper` implementations to generate Java source.

```mermaid
graph TB
    subgraph "Dumper Hierarchy"
        AbstractClassFileDumper["AbstractClassFileDumper"]
        ClassFileDumperNormal["ClassFileDumperNormal"]
        ClassFileDumperEnum["ClassFileDumperEnum"]
        ClassFileDumperInterface["ClassFileDumperInterface"]
        ClassFileDumperAnnotation["ClassFileDumperAnnotation"]
    end
    
    subgraph "Formatting Tools"
        Dumper["Dumper (Interface)"]
        TypeUsageCollector["TypeUsageCollector"]
        TypeUsageInformation["TypeUsageInformation"]
    end
    
    AbstractClassFileDumper -.-> ClassFileDumperNormal
    AbstractClassFileDumper -.-> ClassFileDumperEnum
    
    ClassFileDumperNormal -->|"uses"| Dumper
    ClassFileDumperEnum -->|"uses"| Dumper
    
    Dumper -->|"tracks"| TypeUsageInformation
    TypeUsageCollector -->|"populates"| TypeUsageInformation
```

### Dumper Types

- **`ClassFileDumperNormal`**: Standard class output [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java:13]().
- **`ClassFileDumperEnum`**: Specialized output for `enum` types, handling entry formatting [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:22]().
- **`AbstractClassFileDumper`**: Provides shared logic for headers, imports, and comments [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:35]().

### Import Management
The system uses `TypeUsageCollector` to scan the analyzed code for all types. `AbstractClassFileDumper.dumpImports` then filters these (e.g., removing `java.lang` imports if configured) to generate the final import list [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:111-157]().

**Sources:** [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:54-110](), [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:79-118](), [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java:48-76]()

---

# Page: Data Flow and Pipeline

# Data Flow and Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/BytecodeMeta.java](src/org/benf/cfr/reader/bytecode/BytecodeMeta.java)
- [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java](src/org/benf/cfr/reader/bytecode/CodeAnalyser.java)
- [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java](src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecovery.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecovery.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryImpl.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryImpl.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryNone.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryNone.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Cleaner.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Cleaner.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/CompareByIndex.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/CompareByIndex.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Misc.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Misc.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/RemoveDeterministicJumps.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/RemoveDeterministicJumps.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/rewriters/AccountingRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/parse/rewriters/AccountingRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/PeerTries.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/PeerTries.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java](src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java)
- [src/org/benf/cfr/reader/entities/ClassFile.java](src/org/benf/cfr/reader/entities/ClassFile.java)
- [src/org/benf/cfr/reader/entities/Method.java](src/org/benf/cfr/reader/entities/Method.java)
- [src/org/benf/cfr/reader/util/DecompilerComment.java](src/org/benf/cfr/reader/util/DecompilerComment.java)
- [src/org/benf/cfr/reader/util/DecompilerComments.java](src/org/benf/cfr/reader/util/DecompilerComments.java)
- [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java](src/org/benf/cfr/reader/util/getopt/OptionsImpl.java)

</details>



## Purpose and Scope

This document explains how bytecode flows through CFR from initial loading to final Java source output. It covers the multi-stage transformation pipeline that progressively refines bytecode instructions into structured Java code, including the intermediate representations (Op01 through Op04) and the orchestration mechanisms that manage this flow.

For details on individual pipeline stages, see [Bytecode Analysis Pipeline](#4). For information about the type system used throughout this pipeline, see [Type System](#6). For output generation specifics, see [Output Generation](#9).

## High-Level Data Flow

The CFR decompiler processes bytecode through a linear pipeline with four major transformation stages, each producing progressively more structured representations:

```mermaid
graph LR
    subgraph "Loading Phase"
        ByteData["Raw Bytecode<br/>(byte[])"]
        ClassFile["ClassFile Entity<br/>Parsed Structure"]
    end
    
    subgraph "Entry Point"
        Driver["Driver.doClass()"]
        CodeAnalyser["CodeAnalyser.getAnalysis()"]
    end
    
    subgraph "Transformation Pipeline"
        Op01["Op01WithProcessedDataAndByteJumps<br/>Raw Instructions + Jumps"]
        Op02["Op02WithProcessedDataAndRefs<br/>Stack + Exceptions"]
        Op03["Op03SimpleStatement<br/>SSA Form + Control Flow"]
        Op04["Op04StructuredStatement<br/>Nested Blocks"]
    end
    
    subgraph "Output Phase"
        Dumper["ClassFileDumper<br/>Java Source"]
    end
    
    ByteData --> ClassFile
    Driver --> ClassFile
    ClassFile --> CodeAnalyser
    CodeAnalyser --> Op01
    Op01 -->|convertToOp02| Op02
    Op02 -->|convertToOp03List| Op03
    Op03 -->|createInitialStructuredBlock| Op04
    Op04 --> Dumper
```

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:81-827](), [src/org/benf/cfr/reader/entities/ClassFile.java:91-134]()

## Loading and Initial Parsing

Bytecode enters CFR through one of two entry points: command-line (`Main.main()`) or programmatic API (`PluginRunner`). Both converge on the `Driver` class, which coordinates loading and analysis.

```mermaid
graph TB
    subgraph "Entry Points"
        Main["Main.main()"]
        PluginRunner["PluginRunner"]
    end
    
    subgraph "Driver Layer"
        Driver["Driver.doClass()"]
        DCCommonState["DCCommonState<br/>Global State + Cache"]
    end
    
    subgraph "Loading"
        ClassFileSource["ClassFileSourceImpl"]
        ClassCache["ClassCache"]
        ByteData["byte[] from disk/jar"]
    end
    
    subgraph "Parsing"
        ClassFile["ClassFile Constructor"]
        ConstantPool["ConstantPool"]
        Methods["List&lt;Method&gt;"]
        Fields["List&lt;ClassFileField&gt;"]
        AttributeCode["AttributeCode<br/>Raw Bytecode"]
    end
    
    Main --> Driver
    PluginRunner --> Driver
    Driver --> DCCommonState
    DCCommonState --> ClassFileSource
    ClassFileSource --> ByteData
    ByteData --> ClassFile
    ClassFile --> ConstantPool
    ClassFile --> Methods
    ClassFile --> Fields
    Methods --> AttributeCode
```

The loading process:

1. **File Resolution** - `ClassFileSourceImpl` resolves the path, handling JARs and file system locations.
2. **Raw Parsing** - `ClassFile` constructor parses the class file structure using fixed byte offsets for magic, version, and constant pool counts [src/org/benf/cfr/reader/entities/ClassFile.java:93-97]().
3. **Constant Pool** - `ConstantPool` is parsed early as it's referenced by almost all other structures [src/org/benf/cfr/reader/entities/ClassFile.java:101]().
4. **Member Parsing** - Methods and fields are parsed using `ContiguousEntityFactory` [src/org/benf/cfr/reader/entities/Method.java:119-120]().
5. **Code Attributes** - Each method's bytecode resides in an `AttributeCode` attribute [src/org/benf/cfr/reader/entities/Method.java:145-151]().

**Sources:** [src/org/benf/cfr/reader/entities/ClassFile.java:91-143](), [src/org/benf/cfr/reader/entities/Method.java:105-151]()

## Pipeline Orchestration by CodeAnalyser

The `CodeAnalyser` class orchestrates the entire transformation pipeline for a single method. It is created per-method and invoked via `Method.getAnalysis()`.

```mermaid
graph TB
    subgraph "Method Entry"
        Method["Method.getAnalysis()"]
        CodeAnalyser["CodeAnalyser.getAnalysis()"]
    end
    
    subgraph "Recovery System"
        RecoveryOptions["RecoveryOptions Array<br/>10 progressive strategies"]
        BytecodeMeta["BytecodeMeta<br/>Instruction scanning"]
    end
    
    subgraph "Core Pipeline"
        getInstrs["getInstrs()<br/>Parse JVMInstr"]
        getAnalysisInner["getAnalysisInner()<br/>Main transformation"]
        
        Stage1["Op01: Raw Instructions"]
        Stage2["Op02: Stack Analysis"]
        Stage3["Op03: SSA + Control Flow"]
        Stage4["Op04: Structured Code"]
    end
    
    subgraph "Output"
        AnalysisResult["AnalysisResult<br/>Op04 + Comments"]
        DecompilerComments["DecompilerComments<br/>Warnings"]
    end
    
    Method --> CodeAnalyser
    CodeAnalyser --> BytecodeMeta
    CodeAnalyser --> getInstrs
    getInstrs --> Stage1
    
    CodeAnalyser --> getAnalysisInner
    getAnalysisInner --> Stage1
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    
    Stage4 --> AnalysisResult
    
    AnalysisResult -.failure.-> RecoveryOptions
    RecoveryOptions --> getAnalysisInner
    
    AnalysisResult --> DecompilerComments
```

**Key orchestration methods:**

| Method | Purpose |
|--------|---------|
| `getAnalysis()` | Entry point with recovery loop [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:166-239]() |
| `getInstrs()` | Parse raw bytecode into Op01 list [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:255-274]() |
| `getAnalysisInner()` | Main pipeline execution [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:291-827]() |
| `getAnalysisOrWrapFail()` | Exception wrapper for recovery [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:276-284]() |

The orchestration follows this pattern:

1. **Pre-scan** - `BytecodeMeta` quickly scans instructions for flags like monitors, exceptions, or specific bytecode patterns [src/org/benf/cfr/reader/bytecode/BytecodeMeta.java:18-124]().
2. **Initial attempt** - Execute pipeline with default options.
3. **Recovery loop** - On failure, try up to 10 recovery strategies defined in `recover0` through `recoverMalformed2a` [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:99-161]().
4. **Result selection** - Choose the best result based on success status and decompiler comments [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:209-222]().

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:166-284](), [src/org/benf/cfr/reader/bytecode/BytecodeMeta.java:18-124]()

## Stage 1: Op01 - Raw Bytecode Instructions

The first transformation converts raw bytes into a graph of `Op01WithProcessedDataAndByteJumps` nodes, one per JVM instruction.

```mermaid
graph LR
    subgraph "Input"
        RawBytes["AttributeCode<br/>byte[] rawData"]
    end
    
    subgraph "Parsing"
        JVMInstr["JVMInstr.find()<br/>Opcode lookup"]
        CreateOp["createOperation()<br/>Parse operands"]
    end
    
    subgraph "Op01 Graph"
        Op01Nodes["List&lt;Op01...&gt;<br/>Instruction nodes"]
        Jumps["Jump targets<br/>by byte offset"]
        Sentinel["Sentinel NOP at -1<br/>Graph root"]
    end
    
    RawBytes --> JVMInstr
    JVMInstr --> CreateOp
    CreateOp --> Sentinel
    CreateOp --> Op01Nodes
    Op01Nodes --> Jumps
```

**Data structure:** Each `Op01WithProcessedDataAndByteJumps` contains the opcode (`JVMInstr`), the raw operand bytes, and the original offset [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op01WithProcessedDataAndByteJumps.java:1-50]().

**Key characteristics:**
- One-to-one mapping with bytecode instructions.
- Jump targets are initially stored as byte offsets.
- A sentinel NOP at offset -1 serves as the graph root [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:271]().

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:255-274](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op01WithProcessedDataAndByteJumps.java:1-50]()

## Stage 2: Op02 - Stack and Exception Analysis

Op02 performs stack simulation, exception block insertion, JSR processing, and variable liveness analysis.

```mermaid
graph TB
    subgraph "Op01 to Op02"
        Op01List["List&lt;Op01...&gt;"]
        CreateOp02["op1.createOp2()"]
        Op02List["List&lt;Op02...&gt;"]
    end
    
    subgraph "Graph Construction"
        ResolveJumps["Resolve jump offsets<br/>to node indices"]
        SourceTarget["Build source/target<br/>relationships"]
    end
    
    subgraph "Stack Simulation"
        StackSim["StackSim.populateStackInfo()"]
        StackEntry["StackEntry objects<br/>track data flow"]
        Merge["Merge stacks at<br/>control flow joins"]
    end
    
    subgraph "Exception Processing"
        ExceptionAgg["ExceptionAggregator"]
        InsertBlocks["insertExceptionBlocks()"]
        FAKE_CATCH["Insert FAKE_CATCH<br/>pseudo-instructions"]
    end
    
    subgraph "JSR Processing"
        ProcessJSR["processJSR()<br/>Handle subroutines"]
        CloneNodes["Clone nodes for<br/>JSR/RET paths"]
    end
    
    subgraph "Liveness"
        StorageLiveness["discoverStorageLiveness()"]
        SlotAnalysis["Variable slot reuse<br/>detection"]
    end
    
    Op01List --> CreateOp02
    CreateOp02 --> Op02List
    Op02List --> ResolveJumps
    ResolveJumps --> SourceTarget
    
    SourceTarget --> StackSim
    StackSim --> StackEntry
    StackEntry --> Merge
    
    SourceTarget --> ExceptionAgg
    ExceptionAgg --> InsertBlocks
    InsertBlocks --> FAKE_CATCH
    
    FAKE_CATCH --> ProcessJSR
    ProcessJSR --> CloneNodes
    
    CloneNodes --> StorageLiveness
    StorageLiveness --> SlotAnalysis
```

**Key Op02 transformations:**

| Transformation | Purpose |
|----------------|---------|
| Stack simulation | Simulate JVM stack at each instruction to determine producers/consumers [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:198-262]() |
| Exception insertion | Insert try-catch structure and handle `FAKE_CATCH` instructions [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:1859-2080]() |
| JSR processing | Inline subroutines by cloning nodes for JSR/RET paths [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:2082-2340]() |
| Liveness analysis | Detect variable slot reuse and calculate storage liveness [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:2342-2640]() |

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:318-461](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:58-120]()

## Stage 3: Op03 - SSA Form and Control Flow

Op03 converts stack-based operations to SSA form and applies pattern-based rewriters to identify control flow structures.

```mermaid
graph TB
    subgraph "Op02 to Op03"
        Op02List["List&lt;Op02...&gt;"]
        ConvertOp03["convertToOp03List()"]
        Op03List["List&lt;Op03SimpleStatement&gt;"]
    end
    
    subgraph "SSA Assignment"
        AssignSSA["assignSSAIdentifiers()"]
        SSAIdent["SSAIdent per LValue<br/>per definition point"]
        Merge["Merge SSA at control<br/>flow joins"]
    end
    
    subgraph "Control Flow Rewriters"
        SwitchReplacer["SwitchReplacer<br/>Raw switch → case/break"]
        LoopIdentifier["LoopIdentifier<br/>Detect while/do loops"]
        ConditionalRewriter["ConditionalRewriter<br/>Detect if/else"]
        FinallyRewriter["FinallyRewriter<br/>Extract finally blocks"]
    end
    
    subgraph "Code Cleanup"
        LValueProp["LValueProp<br/>Inline single-use vars"]
        Cleaner["Cleaner<br/>Remove unreachable code"]
        TopSort["Op03Blocks.topologicalSort()"]
    end
    
    Op02List --> ConvertOp03
    ConvertOp03 --> Op03List
    
    Op03List --> AssignSSA
    AssignSSA --> SSAIdent
    SSAIdent --> Merge
    
    Merge --> SwitchReplacer
    SwitchReplacer --> LoopIdentifier
    LoopIdentifier --> ConditionalRewriter
    ConditionalRewriter --> FinallyRewriter
    
    FinallyRewriter --> LValueProp
    LValueProp --> Cleaner
    Cleaner -.optional.-> TopSort
```

**Major rewriters in execution order:**

| Rewriter | Purpose |
|----------|---------|
| `SwitchReplacer` | Convert tableswitch/lookupswitch to high-level Switch/Case [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:517-518]() |
| `FinallyRewriter` | Extract duplicated finally code via graph isomorphism [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:548]() |
| `ConditionalRewriter` | Collapse conditional jumps into if/else [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:632-643]() |
| `LoopIdentifier` | Identify while/do-while loops via back-jumps [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:681]() |

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:469-695](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:75-100]()

## Stage 4: Op04 - Structured Code

Op04 converts the linear Op03 list into a hierarchical tree of nested blocks suitable for Java source generation.

```mermaid
graph TB
    subgraph "Op03 to Op04"
        Op03List["List&lt;Op03SimpleStatement&gt;"]
        CreateBlock["createInitialStructuredBlock()"]
        Op04Root["Op04StructuredStatement<br/>Tree root"]
    end
    
    subgraph "Nesting Algorithm"
        BlockStack["Stack&lt;BlockIdentifier&gt;<br/>Active scopes"]
        ClaimBlock["claimBlock()<br/>Parent claims children"]
        BuildNested["buildNestedBlocks()"]
    end
    
    subgraph "Structured Statements"
        Block["Block<br/>{ statements }"]
        StructuredIf["StructuredIf"]
        StructuredWhile["StructuredWhile"]
        StructuredSwitch["StructuredSwitch"]
        StructuredTry["StructuredTry"]
    end
    
    subgraph "Transformers"
        LabelExtract["LabelledBlockExtractor"]
        TryCatchTidier["TryCatchTidier"]
        Inliner["Inliner"]
        GotoRemover["StructuredGotoRemover"]
    end
    
    Op03List --> CreateBlock
    CreateBlock --> BuildNested
    BuildNested --> BlockStack
    BlockStack --> ClaimBlock
    
    ClaimBlock --> Block
    Block --> StructuredIf
    Block --> StructuredWhile
    Block --> StructuredSwitch
    Block --> StructuredTry
    
    StructuredTry --> Op04Root
    Op04Root --> LabelExtract
    LabelExtract --> TryCatchTidier
    TryCatchTidier --> Inliner
    Inliner --> GotoRemover
```

**Nesting algorithm** (`buildNestedBlocks()`):
- Processes statements sequentially, maintaining a stack of active block scopes [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java:412-586]().
- Parent statements "claim" blocks via `claimBlock()`, establishing parent-child relationships [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:723-737]().

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:696-827](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java:47-84]()

## Recovery and Error Handling

CFR employs a sophisticated recovery system with 10 progressive strategies to handle malformed or obfuscated bytecode.

```mermaid
graph TB
    subgraph "Recovery Loop"
        Attempt["Attempt pipeline<br/>with current options"]
        Check{Success?}
        NextPass["Try next recovery pass"]
        Done["Return best result"]
    end
    
    subgraph "Recovery Strategies"
        R0["recover0: Type clash recovery"]
        R0a["recover0a: Conditional propagation"]
        RPre1["recoverPre1: Topological sort"]
        R1["recover1: Aggressive sorting"]
        R2["recover2: Extra aggressive"]
        R3["recover3: Comment monitors"]
        R3a["recover3a: Do-while extension"]
        RIgnore["recoverIgnoreExceptions"]
        RMalformed["recoverMalformed2a"]
    end
    
    subgraph "Options Modified"
        TypeClash["RECOVER_TYPECLASHES"]
        TopSort["FORCE_TOPSORT"]
        CondProp["FORCE_COND_PROPAGATE"]
        PruneEx["FORCE_PRUNE_EXCEPTIONS"]
        CommentMon["COMMENT_MONITORS"]
        Malformed["ALLOW_MALFORMED_SWITCH"]
    end
    
    subgraph "Comments"
        DecompComment["DecompilerComments<br/>Track recovery actions"]
        Warnings["User-visible warnings"]
    end
    
    Attempt --> Check
    Check -->|Fail| NextPass
    Check -->|Success| Done
    NextPass --> R0
    R0 --> R0a
    R0a --> RPre1
    RPre1 --> R1
    R1 --> R2
    R2 --> R3
    R3 --> R3a
    R3a --> RIgnore
    RIgnore --> RMalformed
    RMalformed --> Done
    
    R0 --> TypeClash
    RPre1 --> TopSort
    RPre1 --> CondProp
    RPre1 --> PruneEx
    R3 --> CommentMon
    RMalformed --> Malformed
    
    Done --> DecompComment
    DecompComment --> Warnings
```

**Recovery system architecture:**
- The recovery array defines `RecoveryOptions` objects that override decompiler options like `FORCE_TOPSORT` or `RECOVER_TYPECLASHES` [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:99-161]().
- `DecompilerComment` constants track what recovery actions were taken (e.g., `UNABLE_TO_STRUCTURE`, `AGGRESSIVE_EXCEPTION_AGG`) [src/org/benf/cfr/reader/util/DecompilerComment.java:10-46]().

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:98-226](), [src/org/benf/cfr/reader/util/DecompilerComment.java:1-95]()

## Integration with Output Generation

Once Op04 is complete, the structured code flows to output generation through whole-class analysis passes.

```mermaid
graph LR
    subgraph "Op04 Complete"
        Root["Op04StructuredStatement<br/>Method body tree"]
        Metadata["DecompilerComments<br/>Analysis warnings"]
    end
    
    subgraph "Pre-Output Processing"
        WholeClass["CodeAnalyserWholeClass<br/>Whole-class analysis"]
        TypeUsage["TypeUsageCollector<br/>Import collection"]
    end
    
    subgraph "Dumper Selection"
        ClassType{Class Type?}
        Normal["ClassFileDumperNormal"]
        Enum["ClassFileDumperEnum"]
        Interface["ClassFileDumperInterface"]
        Record["ClassFileDumperRecord"]
    end
    
    subgraph "Output"
        DumperFactory["DumperFactory"]
        Dumper["Dumper<br/>Formatting/Indentation"]
        JavaSource["Java Source Code"]
    end
    
    Root --> WholeClass
    Metadata --> WholeClass
    WholeClass --> TypeUsage
    
    TypeUsage --> ClassType
    ClassType --> Normal
    ClassType --> Enum
    ClassType --> Interface
    ClassType --> Record
    
    Normal --> DumperFactory
    Enum --> DumperFactory
    Interface --> DumperFactory
    Record --> DumperFactory
    
    DumperFactory --> Dumper
    Dumper --> JavaSource
```

**Post-pipeline processing:**
`CodeAnalyserWholeClass` performs cross-method analysis, such as enum desugaring via `EnumClassRewriter.rewriteEnumClass()` or record desugaring [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:46-95]().

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:35-95](), [src/org/benf/cfr/reader/entities/ClassFile.java:134]()

---

# Page: Key Abstractions

# Key Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AnonymousClassConstructorRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AnonymousClassConstructorRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/IllegalGenericRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/IllegalGenericRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java](src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/AbstractStructuredStatement.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/AbstractStructuredStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredIter.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredIter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/placeholder/AbstractPlaceholder.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/placeholder/AbstractPlaceholder.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java](src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/BoundSuperCollector.java](src/org/benf/cfr/reader/bytecode/analysis/types/BoundSuperCollector.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java](src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericBaseInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericBaseInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaIntersectionTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaIntersectionTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaWildcardTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaWildcardTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java](src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java](src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java)

</details>



## Purpose and Scope

This page documents the fundamental abstractions that form the conceptual foundation of CFR's decompiler architecture. These abstractions represent the core data structures and interfaces through which bytecode is loaded, analyzed, and transformed into structured Java source code.

For details on how these abstractions flow through the transformation pipeline, see [Data Flow and Pipeline](#3.2). For implementation details of specific pipeline stages, see [Bytecode Analysis Pipeline](#4). For the type system implementation details, see [Type System](#6).

---

## Core Entity Abstractions

### ClassFile

`ClassFile` is the root entity representing a fully parsed Java class file. It encapsulates all class-level information including metadata, methods, fields, attributes, and relationships to other classes.

```mermaid
graph TB
    ClassFile["ClassFile"]
    
    subgraph "Core Components"
        ConstantPool["ConstantPool<br/>cp"]
        AccessFlags["Set&lt;AccessFlag&gt;<br/>accessFlags"]
        ClassSignature["ClassSignature<br/>classSignature"]
        ThisClass["ConstantPoolEntryClass<br/>thisClass"]
    end
    
    subgraph "Members"
        Methods["List&lt;Method&gt;<br/>methods"]
        Fields["List&lt;ClassFileField&gt;<br/>fields"]
        FakeMethods["FakeMethods<br/>fakeMethods"]
    end
    
    subgraph "Metadata & Relationships"
        Attributes["AttributeMap<br/>attributes"]
        InnerClasses["Map&lt;JavaTypeInstance, Pair&lt;InnerClassAttributeInfo, ClassFile&gt;&gt;<br/>innerClassesByTypeInfo"]
        BoundSupers["BindingSuperContainer<br/>boundSuperClasses"]
        DumpHelper["ClassFileDumper<br/>dumpHelper"]
    end
    
    subgraph "Analysis State"
        BegunAnalysis["boolean<br/>begunAnalysis"]
        Comments["DecompilerComments<br/>decompilerComments"]
        Hidden["boolean<br/>hiddenInnerClass"]
    end
    
    ClassFile --> ConstantPool
    ClassFile --> AccessFlags
    ClassFile --> ClassSignature
    ClassFile --> ThisClass
    ClassFile --> Methods
    ClassFile --> Fields
    ClassFile --> FakeMethods
    ClassFile --> Attributes
    ClassFile --> InnerClasses
    ClassFile --> BoundSupers
    ClassFile --> DumpHelper
    ClassFile --> BegunAnalysis
    ClassFile --> Comments
    ClassFile --> Hidden
```

**Key Responsibilities:**
- **Class Identity**: Maintains the class name, access flags, and version information [src/org/benf/cfr/reader/entities/ClassFile.java:114-119]()
- **Member Management**: Stores and provides access to methods and fields [src/org/benf/cfr/reader/entities/ClassFile.java:106-108]()
- **Type Hierarchy**: Tracks superclass and interface relationships via `BindingSuperContainer` [src/org/benf/cfr/reader/entities/ClassFile.java:132]()
- **Inner Class Resolution**: Manages relationships with inner/outer classes [src/org/benf/cfr/reader/entities/ClassFile.java:110]()
- **Constant Pool**: Provides access to the constant pool for all members [src/org/benf/cfr/reader/entities/ClassFile.java:101]()
- **Output Strategy**: Selects appropriate dumper based on class type (normal, interface, enum, annotation, record, module) [src/org/benf/cfr/reader/entities/ClassFile.java:134]()

**Sources:** [src/org/benf/cfr/reader/entities/ClassFile.java:91-353]()

---

### Method

`Method` represents a single method or constructor in a class file, encapsulating its bytecode, signature, attributes, and analysis state.

```mermaid
graph TB
    Method["Method"]
    
    subgraph "Identity & Signature"
        MethodPrototype["MethodPrototype<br/>methodPrototype"]
        AccessFlags["EnumSet&lt;AccessFlagMethod&gt;<br/>accessFlags"]
        ConstructorFlag["MethodConstructor<br/>isConstructor"]
        Name["getName()"]
    end
    
    subgraph "Code & Analysis"
        CodeAttribute["AttributeCode<br/>codeAttribute"]
        Analysis["getAnalysis()<br/>returns Op04StructuredStatement"]
        VariableNamer["VariableNamer<br/>variableNamer"]
    end
    
    subgraph "Metadata"
        Attributes["AttributeMap<br/>attributes"]
        Comments["DecompilerComments<br/>comments"]
        Visibility["Visibility<br/>hidden"]
        LocalClasses["Map&lt;JavaRefTypeInstance, String&gt;<br/>localClasses"]
    end
    
    subgraph "References"
        ClassFile["ClassFile<br/>classFile"]
        ConstantPool["ConstantPool<br/>cp"]
    end
    
    Method --> MethodPrototype
    Method --> AccessFlags
    Method --> ConstructorFlag
    Method --> CodeAttribute
    Method --> Analysis
    Method --> VariableNamer
    Method --> Attributes
    Method --> Comments
    Method --> Visibility
    Method --> LocalClasses
    Method --> ClassFile
    Method --> ConstantPool
```

**Key Responsibilities:**
- **Method Signature**: Maintains the method prototype with parameters, return type, and generics [src/org/benf/cfr/reader/entities/Method.java:97]()
- **Code Analysis**: Provides access to analyzed bytecode via `getAnalysis()` which returns `Op04StructuredStatement` [src/org/benf/cfr/reader/entities/Method.java:304-320]()
- **Constructor Detection**: Identifies and handles different constructor types (normal, enum, static) [src/org/benf/cfr/reader/entities/Method.java:126-138]()
- **Variable Naming**: Manages variable naming strategy through `VariableNamer` [src/org/benf/cfr/reader/entities/Method.java:96]()
- **Visibility Control**: Tracks whether method should be hidden (synthetic, bridge, dead code) [src/org/benf/cfr/reader/entities/Method.java:99]()
- **Local Class Tracking**: Records method-scoped classes and anonymous classes [src/org/benf/cfr/reader/entities/Method.java:101]()

**Sources:** [src/org/benf/cfr/reader/entities/Method.java:45-206]()

---

### MethodPrototype

`MethodPrototype` represents a method's signature including parameters, return type, generic type parameters, and parameter metadata. It is distinct from `Method` to allow signature manipulation independent of the method body.

```mermaid
graph TB
    MethodPrototype["MethodPrototype"]
    
    subgraph "Core Signature"
        Name["String name"]
        Args["List&lt;JavaTypeInstance&gt; args"]
        Result["JavaTypeInstance result"]
        OriginalDescriptor["String originalDescriptor"]
    end
    
    subgraph "Generic Information"
        FormalTypeParams["List&lt;FormalTypeParameter&gt;<br/>formalTypeParameters"]
        DescriptorProto["MethodPrototype<br/>descriptorProto"]
    end
    
    subgraph "Parameter Details"
        ParameterLValues["List&lt;ParameterLValue&gt;<br/>parameterLValues"]
        Hidden["Set&lt;Integer&gt; hidden"]
        InnerOuterThis["boolean innerOuterThis"]
        SyntheticArgs["List&lt;Slot&gt; syntheticArgs"]
        SyntheticCapture["List&lt;Slot&gt; syntheticCaptureArgs"]
    end
    
    subgraph "Flags & Context"
        InstanceMethod["boolean instanceMethod"]
        Varargs["boolean varargs"]
        ExceptionTypes["List&lt;JavaTypeInstance&gt;<br/>exceptionTypes"]
    end
    
    subgraph "References"
        ClassFile["ClassFile classFile"]
        VariableNamer["VariableNamer variableNamer"]
    end
    
    MethodPrototype --> Name
    MethodPrototype --> Args
    MethodPrototype --> Result
    MethodPrototype --> OriginalDescriptor
    MethodPrototype --> FormalTypeParams
    MethodPrototype --> DescriptorProto
    MethodPrototype --> ParameterLValues
    MethodPrototype --> Hidden
    MethodPrototype --> InnerOuterThis
    MethodPrototype --> SyntheticArgs
    MethodPrototype --> SyntheticCapture
    MethodPrototype --> InstanceMethod
    MethodPrototype --> Varargs
    MethodPrototype --> ExceptionTypes
    MethodPrototype --> ClassFile
    MethodPrototype --> VariableNamer
```

**Key Responsibilities:**
- **Signature Definition**: Stores method name, parameter types, and return type [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java:68-77]()
- **Generic Type Parameters**: Maintains formal type parameters (e.g., `<T extends Comparable<T>>`) [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java:68]()
- **Parameter Metadata**: Tracks which parameters are hidden (synthetic, outer this, captured) [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java:71-83]()
- **Descriptor Duality**: Maintains both signature-based and descriptor-based prototypes [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java:63]()
- **Type Binding**: Provides generic type binding for method invocations [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java:409-463]()
- **Varargs Support**: Handles variable-argument methods [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java:76]()

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java:36-146]()

---

## Intermediate Representation Abstractions

### The Op0X Pipeline

CFR transforms bytecode through four distinct intermediate representations, each progressively adding structure and semantic information:

```mermaid
graph LR
    subgraph "Op01: Raw Instructions"
        Op01["Op01WithProcessedDataAndByteJumps"]
        Op01Desc["• JVMInstr instructions<br/>• Byte offsets<br/>• Jump targets<br/>• Constant pool entries"]
    end
    
    subgraph "Op02: Stack Analysis"
        Op02["Op02WithProcessedDataAndRefs"]
        Op02Desc["• Stack simulation<br/>• Exception blocks inserted<br/>• Variable liveness<br/>• JSR processing"]
    end
    
    subgraph "Op03: SSA Form"
        Op03["Op03SimpleStatement"]
        Op03Desc["• SSA identifiers<br/>• Control flow graph<br/>• Statement abstraction<br/>• Loop/switch detection"]
    end
    
    subgraph "Op04: Structured Code"
        Op04["Op04StructuredStatement"]
        Op04Desc["• Nested blocks<br/>• Structured statements<br/>• Variable scopes<br/>• Output-ready"]
    end
    
    Op01 -->|"convertToOp02<br/>createOp2"| Op02
    Op02 -->|"convertToOp03List"| Op03
    Op03 -->|"createInitialStructuredBlock"| Op04
    
    Op01 --> Op01Desc
    Op02 --> Op02Desc
    Op03 --> Op03Desc
    Op04 --> Op04Desc
```

**Pipeline Characteristics:**

| Stage | Node Type | Graph Structure | Key Feature | Primary Use |
|-------|-----------|-----------------|-------------|-------------|
| **Op01** | `Op01WithProcessedDataAndByteJumps` | Directed graph with jump edges | Raw JVM instructions | Initial parsing |
| **Op02** | `Op02WithProcessedDataAndRefs` | Graph with exception edges | Stack-typed operations | Stack analysis |
| **Op03** | `Op03SimpleStatement` | Control flow graph | SSA form statements | Control flow analysis |
| **Op04** | `Op04StructuredStatement` | Tree with residual edges | Nested block structure | Code generation |

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:318-327](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:1340-1402](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:723-737]()

---

### Op01WithProcessedDataAndByteJumps

The first intermediate representation directly models JVM bytecode instructions with jump relationships.

```mermaid
graph TB
    Op01["Op01WithProcessedDataAndByteJumps"]
    
    subgraph "Instruction Data"
        JVMInstr["JVMInstr instr"]
        RawData["byte[] rawData"]
        ByteOffset["int originalRawOffset"]
        CPEntries["ConstantPoolEntry[] cpEntries"]
    end
    
    subgraph "Graph Structure"
        Targets["List&lt;Op01&gt; targets"]
        Sources["List&lt;Op01&gt; sources"]
        Index["InstrIndex index"]
    end
    
    subgraph "Transformation"
        CreateOp02["createOp2()<br/>returns Op02WithProcessedDataAndRefs"]
        GetJumps["getAbsoluteIndexJumps()<br/>resolve jump targets"]
    end
    
    Op01 --> JVMInstr
    Op01 --> RawData
    Op01 --> ByteOffset
    Op01 --> CPEntries
    Op01 --> Targets
    Op01 --> Sources
    Op01 --> Index
    Op01 --> CreateOp02
    Op01 --> GetJumps
```

**Key Characteristics:**
- **Instruction-Level**: Each node represents a single JVM instruction [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op01WithProcessedDataAndByteJumps.java:28-29]()
- **Jump Resolution**: Maintains explicit edges for all jump targets (goto, if, switch, JSR) [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:333-357]()
- **Constant Pool Access**: Direct access to constant pool entries referenced by instruction [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op01WithProcessedDataAndByteJumps.java:26]()
- **Byte Offsets**: Preserves original bytecode offsets for debugging and exception handler ranges [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op01WithProcessedDataAndByteJumps.java:25]()

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:255-274](), [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:318-357]()

---

### Op02WithProcessedDataAndRefs

The second intermediate representation adds stack simulation and exception handling structure.

```mermaid
graph TB
    Op02["Op02WithProcessedDataAndRefs"]
    
    subgraph "Stack Information"
        StackDepth["long stackDepthBeforeExecution"]
        StackConsumed["List&lt;StackEntryHolder&gt; stackConsumed"]
        StackProduced["List&lt;StackEntryHolder&gt; stackProduced"]
        UnconsumedStack["StackSim unconsumedJoinedStack"]
    end
    
    subgraph "Exception Handling"
        ExceptionGroups["List&lt;ExceptionGroup&gt; exceptionGroups"]
        CatchGroups["List&lt;ExceptionGroup.Entry&gt; catchExceptionGroups"]
        Blocks["List&lt;BlockIdentifier&gt; containedInTheseBlocks"]
    end
    
    subgraph "Variable Information"
        SSAIdents["SSAIdentifiers&lt;Slot&gt; ssaIdentifiers"]
        LocalVars["Map&lt;Integer, Ident&gt; localVariablesBySlot"]
        HasCatchParent["boolean hasCatchParent"]
    end
    
    subgraph "Core Data"
        Index["InstrIndex index"]
        Instr["JVMInstr instr"]
        RawData["byte[] rawData"]
        CPEntries["ConstantPoolEntry[] cpEntries"]
    end
    
    subgraph "Transformation"
        ConvertOp03["convertToOp03List()<br/>returns List&lt;Op03SimpleStatement&gt;"]
        PopulateStack["populateStackInfo()<br/>stack simulation"]
        ProcessJSR["processJSR()<br/>subroutine handling"]
        DiscoverLiveness["discoverStorageLiveness()<br/>variable analysis"]
    end
    
    Op02 --> StackDepth
    Op02 --> StackConsumed
    Op02 --> StackProduced
    Op02 --> UnconsumedStack
    Op02 --> ExceptionGroups
    Op02 --> CatchGroups
    Op02 --> Blocks
    Op02 --> SSAIdents
    Op02 --> LocalVars
    Op02 --> HasCatchParent
    Op02 --> Index
    Op02 --> Instr
    Op02 --> RawData
    Op02 --> CPEntries
    Op02 --> ConvertOp03
    Op02 --> PopulateStack
    Op02 --> ProcessJSR
    Op02 --> DiscoverLiveness
```

**Key Characteristics:**
- **Stack Simulation**: Each instruction knows what it consumes from and produces to the stack [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:75-79]()
- **Stack Entry Tracking**: `StackEntryHolder` objects track the flow of values through the stack [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:198-262]()
- **Exception Block Insertion**: Try-catch-finally blocks are inserted as explicit nodes [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:368-394]()
- **Variable Liveness**: Determines which local variable slots are live at each point [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:461]()
- **JSR Processing**: Handles JSR/RET subroutines by cloning instructions [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:444-447]()
- **Block Membership**: Tracks which try/catch/finally blocks contain each instruction [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:67]()

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:57-262](), [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:430-461]()

---

### Op03SimpleStatement

The third intermediate representation uses SSA form and high-level statement abstractions with a control flow graph.

```mermaid
graph TB
    Op03["Op03SimpleStatement"]
    
    subgraph "Control Flow Graph"
        Sources["List&lt;Op03SimpleStatement&gt; sources"]
        Targets["List&lt;Op03SimpleStatement&gt; targets"]
        LinearPrev["Op03SimpleStatement linearlyPrevious"]
        LinearNext["Op03SimpleStatement linearlyNext"]
    end
    
    subgraph "Statement Content"
        Statement["Statement containedStatement"]
        IsNop["boolean isNop"]
        Index["InstrIndex index"]
    end
    
    subgraph "SSA Information"
        SSAIdentifiers["SSAIdentifiers&lt;LValue&gt; ssaIdentifiers"]
        AssignSSA["assignSSAIdentifiers()<br/>static method"]
    end
    
    subgraph "Block Information"
        ContainedIn["Set&lt;BlockIdentifier&gt; containedInBlocks"]
        FirstInBlock["BlockIdentifier firstStatementInThisBlock"]
        ThisBlock["BlockIdentifier thisComparisonBlock"]
    end
    
    subgraph "Transformation"
        CreateOp04["createInitialStructuredBlock()<br/>returns Op04StructuredStatement"]
        MarkBlock["markBlockStatement()"]
        SplitCompound["splitCompound()"]
    end
    
    Op03 --> Sources
    Op03 --> Targets
    Op03 --> LinearPrev
    Op03 --> LinearNext
    Op03 --> Statement
    Op03 --> IsNop
    Op03 --> Index
    Op03 --> SSAIdentifiers
    Op03 --> AssignSSA
    Op03 --> ContainedIn
    Op03 --> FirstInBlock
    Op03 --> ThisBlock
    Op03 --> CreateOp04
    Op03 --> MarkBlock
    Op03 --> SplitCompound
```

**Key Characteristics:**
- **Statement Abstraction**: Contains high-level `Statement` objects rather than JVM instructions [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:60]()
- **SSA Form**: Variables are assigned SSA identifiers ensuring single assignment [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:61]()
- **Control Flow Graph**: Maintains both graph edges and linear ordering [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:52-56]()
- **Block Tracking**: Records membership in try, catch, loop, switch blocks [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:73]()
- **SSA Assignment**: The static method `assignSSAIdentifiers()` performs dataflow analysis to assign unique identifiers [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:688-721]().

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:51-100](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:688-737]()

---

### Op04StructuredStatement

The fourth and final intermediate representation uses a tree of nested blocks suitable for Java source code generation.

```mermaid
graph TB
    Op04["Op04StructuredStatement"]
    
    subgraph "Tree Structure"
        Statement["StructuredStatement<br/>structuredStatement"]
        Parent["Implicit parent via tree"]
        Children["Children via statement type"]
    end
    
    subgraph "Residual Graph"
        Sources["List&lt;Op04StructuredStatement&gt; sources"]
        Targets["List&lt;Op04StructuredStatement&gt; targets"]
        Desc["Unstructured jumps (gotos)"]
    end
    
    subgraph "Block Information"
        BlockMembership["Set&lt;BlockIdentifier&gt; blockMembership"]
        InstrIndex["InstrIndex instrIndex"]
    end
    
    subgraph "Nested Block Construction"
        BuildNested["buildNestedBlocks()<br/>static method"]
        ClaimBlock["claimBlock()<br/>parent claims child"]
        InformBlock["informBlockMembership()"]
    end
    
    subgraph "Transformation Methods"
        Transform["transform()<br/>visitor pattern"]
        Linearize["linearizeStatementsInto()"]
        FlattenBlocks["flattenNonReferencedBlocks()"]
    end
    
    Op04 --> Statement
    Op04 --> Parent
    Op04 --> Children
    Op04 --> Sources
    Op04 --> Targets
    Op04 --> Desc
    Op04 --> BlockMembership
    Op04 --> InstrIndex
    Op04 --> BuildNested
    Op04 --> ClaimBlock
    Op04 --> InformBlock
    Op04 --> Transform
    Op04 --> Linearize
    Op04 --> FlattenBlocks
```

**Key Characteristics:**
- **Tree Structure**: Primary organization is a containment tree matching Java's block nesting [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java:53]()
- **Structured Statements**: Contains `StructuredStatement` objects (Block, StructuredIf, StructuredWhile, etc.) [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java:53]()
- **Residual Graph Edges**: Unstructured jumps (gotos, labeled breaks) maintained as graph edges [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java:51-52]()
- **Nested Block Algorithm**: `buildNestedBlocks()` processes statements sequentially to reconstruct nesting [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java:417-611]()
- **Variable Scope**: Discovers and assigns variable declaration points via `LValueScopeDiscoverer` [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LValueScopeDiscoverer.java]()

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java:47-100](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java:417-611]()

---

## Statement Abstractions

### StructuredStatement Interface

`StructuredStatement` represents a high-level Java statement (like `for`, `while`, or a block `{...}`) after control flow has been recovered.

**Key Implementations:**
- **Block**: A sequence of statements, potentially indented [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:30-36]().
- **StructuredFor**: Represents a standard for-loop with initial, condition, and assignments [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java:32-36]().
- **StructuredIter**: Represents an enhanced for-each loop [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredIter.java:20-24]().

**Key Functions:**
- `linearizeInto(List<StructuredStatement> out)`: Flattens the tree for linear processing [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:184-189]().
- `traceLocalVariableScope(LValueScopeDiscoverer scopeDiscoverer)`: Participates in variable scope detection [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java:108-136]().
- `collectTypeUsages(TypeUsageCollector collector)`: Used for import generation [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:98-104]().

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java](), [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java](), [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java]()

---

## Type System Abstractions

### JavaTypeInstance Hierarchy

CFR's type system is rooted in the `JavaTypeInstance` interface, with implementations covering all Java type categories.

```mermaid
graph TB
    JavaTypeInstance["JavaTypeInstance<br/>(interface)"]
    
    subgraph "Primitive Types"
        RawJavaType["RawJavaType<br/>(enum)"]
        RawTypes["BOOLEAN, BYTE, CHAR<br/>SHORT, INT, LONG<br/>FLOAT, DOUBLE<br/>VOID, NULL"]
    end
    
    subgraph "Reference Types"
        JavaRefTypeInstance["JavaRefTypeInstance<br/>(classes, interfaces)"]
        JavaArrayTypeInstance["JavaArrayTypeInstance<br/>(arrays)"]
    end
    
    subgraph "Generic Types"
        JavaGenericBaseInstance["JavaGenericBaseInstance<br/>(interface)"]
        JavaGenericRefTypeInstance["JavaGenericRefTypeInstance<br/>(List&lt;String&gt;)"]
        JavaGenericPlaceholderTypeInstance["JavaGenericPlaceholderTypeInstance<br/>(T, K, V)"]
        JavaWildcardTypeInstance["JavaWildcardTypeInstance<br/>(? extends X)"]
    end
    
    subgraph "Type Resolution"
        InferredJavaType["InferredJavaType<br/>(dynamic tracking)"]
        GenericTypeBinder["GenericTypeBinder<br/>(T → String)"]
        BindingSuperContainer["BindingSuperContainer<br/>(hierarchy cache)"]
    end
    
    JavaTypeInstance --> RawJavaType
    JavaTypeInstance --> JavaRefTypeInstance
    JavaTypeInstance --> JavaArrayTypeInstance
    JavaTypeInstance --> JavaGenericBaseInstance
    
    RawJavaType --> RawTypes
    
    JavaGenericBaseInstance --> JavaGenericRefTypeInstance
    JavaGenericBaseInstance --> JavaGenericPlaceholderTypeInstance
    JavaGenericBaseInstance --> JavaWildcardTypeInstance
    
    InferredJavaType -.tracks.-> JavaTypeInstance
```

**Key Characteristics:**
- **RawJavaType**: Represents primitives and special types like `VOID` and `NULL`. It defines implicit cast rules [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java:19-54]().
- **JavaRefTypeInstance**: Represents reference types (classes). It handles inner class info and caches supertype bindings [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:25-32]().
- **JavaArrayTypeInstance**: Represents array types, tracking dimensions and underlying types [src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java:17-25]().
- **JavaGenericPlaceholderTypeInstance**: Represents type variables (e.g., `T`) [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java:18-27]().

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java](), [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java](), [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java](), [src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java]()

---

### InferredJavaType

`InferredJavaType` is a mutable wrapper around `JavaTypeInstance` that tracks type information dynamically during analysis. Multiple expressions/LValues point to the same instance to allow type propagation.

**Key Features:**
- **Type Propagation**: When a variable `a` is assigned to `b`, they share an `InferredJavaType`. Refining one refines both [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:16-27]().
- **Clash Resolution**: When multiple types are forced on a single slot (e.g., `Object` vs `String`), `IJTInternal_Clash` finds the common ancestor using `BindingSuperContainer` [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:111-155]().
- **Sources**: Tracks where a type was inferred from (e.g., `LITERAL`, `FIELD`, `FUNCTION`) [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:40-60]().

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:39-187]()

---

### Supporting Abstractions

#### GenericTypeBinder
Maps type variable names (like "T") to concrete `JavaTypeInstance` objects. It is used to resolve generic signatures during method invocation analysis [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java:15-36]().

#### CreationCollector
Tracks object creation (`new`) and subsequent constructor calls (`<init>`). It is responsible for condensing the separate JVM "new" and "init" steps into a single Java `new Object(...)` expression [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:38-151]().

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java](), [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java]()

---

# Page: Bytecode Analysis Pipeline

# Bytecode Analysis Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java](src/org/benf/cfr/reader/bytecode/CodeAnalyser.java)
- [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java](src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java](src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java)
- [src/org/benf/cfr/reader/entities/ClassFile.java](src/org/benf/cfr/reader/entities/ClassFile.java)
- [src/org/benf/cfr/reader/entities/Method.java](src/org/benf/cfr/reader/entities/Method.java)
- [src/org/benf/cfr/reader/util/DecompilerComment.java](src/org/benf/cfr/reader/util/DecompilerComment.java)
- [src/org/benf/cfr/reader/util/DecompilerComments.java](src/org/benf/cfr/reader/util/DecompilerComments.java)
- [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java](src/org/benf/cfr/reader/util/getopt/OptionsImpl.java)

</details>



## Purpose and Scope

The Bytecode Analysis Pipeline is the core transformation system in CFR, responsible for converting raw Java bytecode instructions into structured, decompilable Java source code. This pipeline implements a four-stage transformation process (Op01→Op02→Op03→Op04) where each stage progressively refines the code representation from low-level bytecode to high-level structured statements.

This document covers the architecture and operation of the pipeline stages, the recovery system, and pipeline orchestration. For information about:
- Specific control flow analysis algorithms (loops, switches, conditionals), see [Control Flow Analysis](#7)
- Type system and inference, see [Type System](#6)
- Final output generation, see [Output Generation](#9)
- Structured statement representation, see [Structured Statement System](#11)

---

## Pipeline Architecture

The pipeline transforms bytecode through four distinct intermediate representations, each addressing different aspects of decompilation:

```mermaid
graph TB
    subgraph "Input"
        Raw["AttributeCode<br/>Raw Bytecode Bytes"]
    end
    
    subgraph "Stage 1: Op01"
        Op01["Op01WithProcessedDataAndByteJumps<br/>• JVMInstr objects<br/>• Jump targets identified<br/>• Simple instruction graph"]
    end
    
    subgraph "Stage 2: Op02"
        Op02["Op02WithProcessedDataAndRefs<br/>• Stack simulation (StackSim)<br/>• Exception blocks inserted<br/>• JSR/RET processing<br/>• Variable liveness analysis"]
    end
    
    subgraph "Stage 3: Op03"
        Op03["Op03SimpleStatement<br/>• SSA identifiers assigned<br/>• Loop detection<br/>• Switch expansion<br/>• Conditional structuring<br/>• Finally block extraction"]
    end
    
    subgraph "Stage 4: Op04"
        Op04["Op04StructuredStatement<br/>• Nested block hierarchy<br/>• Properly structured for output<br/>• Label extraction<br/>• Goto removal"]
    end
    
    subgraph "Recovery"
        Recovery["RecoveryOptions<br/>10 progressive strategies<br/>Applied on failure"]
    end
    
    Raw --> Op01
    Op01 -->|"createOp2()"| Op02
    Op02 -->|"convertToOp03List()"| Op03
    Op03 -->|"createInitialStructuredBlock()"| Op04
    
    Op02 -.->|failure| Recovery
    Op03 -.->|failure| Recovery
    Op04 -.->|failure| Recovery
    Recovery -.->|retry| Op01
```

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:81-240]()

---

## Stage 1: Op01 - Raw Bytecode Instructions

### Purpose

Op01 parses raw bytecode into individual instruction objects and builds the initial control flow graph with jump targets identified. This stage provides a simple instruction-level representation that maintains a 1:1 mapping to the original bytecode.

### Key Components

```mermaid
graph LR
    subgraph "Input"
        AttrCode["AttributeCode<br/>rawData: ByteData"]
    end
    
    subgraph "Op01 Construction"
        JVMInstr["JVMInstr enum<br/>• find(byte)"]
        Op01["Op01WithProcessedDataAndByteJumps<br/>• instr: JVMInstr<br/>• rawData: byte[]"]
    end
    
    subgraph "Graph Structure"
        Jumps["Jump Resolution<br/>• getAbsoluteIndexJumps()"]
    end
    
    AttrCode --> JVMInstr
    JVMInstr --> Op01
    Op01 --> Jumps
```

### Implementation

The `getInstrs()` method in `CodeAnalyser` constructs the Op01 list:

1. **Sentinel NOP**: Inserts a fake NOP at index -1 to ensure all instructions have a valid parent (used for exception block insertion) [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:264]().
2. **Instruction Parsing**: Iterates through raw bytecode, creating `Op01WithProcessedDataAndByteJumps` objects [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:255-274]().
3. **Jump Target Resolution**: Links source and target instructions through `addTarget()` and `addSource()` [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:333-357]().

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:245-274](), [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:333-357]()

---

## Stage 2: Op02 - Stack Analysis and Exception Handling

### Purpose

Op02 simulates the JVM stack at each instruction, inserts exception handling blocks, processes JSR/RET subroutines, and performs variable liveness analysis.

### Stack Simulation

The `populateStackInfo()` process walks the instruction graph and simulates stack operations using `StackSim` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:24]().

```mermaid
graph TB
    Start["Start: Entry instruction<br/>empty StackSim"]
    
    subgraph "Per Instruction"
        GetDelta["instr.getStackDelta()"]
        Simulate["stackSim.getChange()"]
        Merge["Merge point?"]
    end
    
    subgraph "Stack Entry Tracking"
        Holder["StackEntryHolder"]
        Consumed["stackConsumed"]
        Produced["stackProduced"]
    end
    
    Start --> GetDelta
    GetDelta --> Simulate
    Simulate --> Holder
    Holder --> Consumed
    Holder --> Produced
    Simulate --> Merge
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:198-262]()

### Exception Block Insertion

The `insertExceptionBlocks()` method transforms exception table entries into explicit control flow using the `ExceptionAggregator` [src/org/benf/cfr/reader/entities/exceptions/ExceptionAggregator.java]().

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:363-394](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:1346-1544]()

---

## Stage 3: Op03 - SSA Form and Control Flow Structuring

### Purpose

Op03 converts the stack-based Op02 representation into SSA (Static Single Assignment) form and applies specialized rewriters to identify high-level control flow structures.

### SSA Identifier Assignment

The `assignSSAIdentifiers()` method gives each variable assignment a unique identifier using `SSAIdentifiers` [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/SSAIdentifiers.java]().

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:688-721]()

### Op03 Rewriters

After SSA assignment, a series of specialized rewriters transform the graph:

| Rewriter | Purpose | File |
|----------|---------|------|
| `LoopIdentifier` | Detect while/do-while loops | [org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java]() |
| `SwitchReplacer` | Convert RawSwitch to structured Switch | [org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java]() |
| `ConditionalRewriter` | Identify if/if-else patterns | [org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java]() |
| `FinallyRewriter` | Extract finally blocks | [org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/FinallyRewriter.java]() |

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:473-697]()

---

## Stage 4: Op04 - Structured Code Generation

### Purpose

Op04 converts the linear list of Op03 statements into a hierarchical tree of nested blocks suitable for Java source code output using `StructuredStatement` [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java]().

### Block Nesting Algorithm

The `buildNestedBlocks()` method walks the Op03 list and constructs a tree. When a block ends, the parent statement "claims" the block via `claimBlock()` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java:460-516]().

### Structural Transformations

After initial block nesting, Op04 applies transformations such as `StructuredGotoRemover` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/StructuredGotoRemover.java]() and `TryCatchTidier`.

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:733-786]()

---

## Recovery System

### Overview

CFR implements a recovery system that tries up to 10 different strategies (e.g., `recover0`, `recover0a`, `recoverPre1`) when decompilation fails [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:99-161]().

| Pass | Key Changes | Trigger |
|------|-------------|---------|
| `recover0` | `RECOVER_TYPECLASHES` | Baseline |
| `recover0a` | `FORCE_COND_PROPAGATE` | Always |
| `recoverPre1` | `FORCE_TOPSORT` | Always |
| `recoverIgnoreExceptions` | `IGNORE_EXCEPTIONS_ALWAYS` | User allowed |

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:98-161](), [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:199-226]()

### Decompiler Comments

Recovery actions are documented via `DecompilerComment` [src/org/benf/cfr/reader/util/DecompilerComment.java](). Common comments include `UNABLE_TO_STRUCTURE` and `AGGRESSIVE_TOPOLOGICAL_SORT`.

**Sources:** [src/org/benf/cfr/reader/util/DecompilerComment.java:1-95](), [src/org/benf/cfr/reader/util/DecompilerComments.java:1-48]()

---

## Pipeline Orchestration

### CodeAnalyser: The Pipeline Orchestrator

The `CodeAnalyser` class coordinates the entire pipeline via `getAnalysis()` [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:166](). It maintains the `analysed` state which caches the `Op04StructuredStatement` result [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:87]().

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:166-239](), [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:291-914]()

---

# Page: Pipeline Overview

# Pipeline Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java](src/org/benf/cfr/reader/bytecode/CodeAnalyser.java)
- [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java](src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java](src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java)
- [src/org/benf/cfr/reader/entities/ClassFile.java](src/org/benf/cfr/reader/entities/ClassFile.java)
- [src/org/benf/cfr/reader/entities/Method.java](src/org/benf/cfr/reader/entities/Method.java)
- [src/org/benf/cfr/reader/util/DecompilerComment.java](src/org/benf/cfr/reader/util/DecompilerComment.java)
- [src/org/benf/cfr/reader/util/DecompilerComments.java](src/org/benf/cfr/reader/util/DecompilerComments.java)
- [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java](src/org/benf/cfr/reader/util/getopt/OptionsImpl.java)

</details>



## Purpose and Scope

This document explains CFR's four-stage bytecode transformation pipeline, the core decompilation engine that converts Java bytecode into structured Java source code. It covers:
- The architecture of the `Op01` $\rightarrow$ `Op02` $\rightarrow$ `Op03` $\rightarrow$ `Op04` pipeline.
- The role of `CodeAnalyser` as the orchestrator.
- The recovery system with 10 progressive strategies.
- The rationale behind this staged architecture.

For detailed information about individual stages, see:
- Op01 stage: [4.2 Op01: Raw Bytecode Instructions]()
- Op02 stage: [4.3 Op02: Stack Analysis and Exception Handling]()
- Op03 stage: [4.4 Op03: SSA Form and Control Flow]()
- Op04 stage: [4.5 Op04: Structured Code Generation]()
- Recovery mechanisms: [4.6 Recovery and Error Handling]()

## Pipeline Architecture

The pipeline transforms bytecode through four intermediate representations, each progressively refining the code structure from raw instructions to properly nested Java blocks.

### Transformation Flow

**Diagram: Four-Stage Pipeline Flow**
```mermaid
graph TB
    subgraph "Input"
        BC["AttributeCode<br/>Raw Bytecode"]
    end
    
    subgraph "Stage 1: Op01"
        JVM["JVMInstr<br/>Instruction Objects"]
        Op01["Op01WithProcessedDataAndByteJumps<br/>Instruction Graph"]
    end
    
    subgraph "Stage 2: Op02"
        Op02["Op02WithProcessedDataAndRefs<br/>Stack-Aware Instructions"]
        Stack["StackSim<br/>Stack Simulation"]
        Ex["ExceptionAggregator<br/>Try-Catch Blocks"]
    end
    
    subgraph "Stage 3: Op03"
        Op03["Op03SimpleStatement<br/>SSA Form"]
        SSA["assignSSAIdentifiers<br/>Static Single Assignment"]
        Loop["LoopIdentifier"]
        Switch["SwitchReplacer"]
        Cond["ConditionalRewriter"]
        Finally["FinallyRewriter"]
    end
    
    subgraph "Stage 4: Op04"
        Op04["Op04StructuredStatement<br/>Nested Blocks"]
        Build["buildNestedBlocks<br/>Hierarchical Structure"]
    end
    
    subgraph "Output"
        Java["Valid Java Code"]
    end
    
    BC --> JVM
    JVM --> Op01
    Op01 -->|"createOp2"| Op02
    Op02 --> Stack
    Op02 --> Ex
    Stack --> Op02
    Ex --> Op02
    Op02 -->|"convertToOp03List"| Op03
    Op03 --> SSA
    SSA --> Loop
    Loop --> Switch
    Switch --> Cond
    Cond --> Finally
    Finally --> Op03
    Op03 -->|"createInitialStructuredBlock"| Op04
    Op04 --> Build
    Build --> Java
```
Sources: [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:291-694]()

### CodeAnalyser: The Pipeline Orchestrator

`CodeAnalyser` is the central controller managing the entire transformation pipeline. It is constructed with an `AttributeCode` object containing raw bytecode and provides `getAnalysis()` which returns the final `Op04StructuredStatement`. [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:81-93]()

**Key Responsibilities:**

| Responsibility | Implementation | Location |
|----------------|----------------|----------|
| Entry Point | `getAnalysis(DCCommonState)` | [CodeAnalyser.java:166-166]() |
| Main Pipeline | `getAnalysisInner(...)` | [CodeAnalyser.java:291-291]() |
| Recovery Orchestration | Recovery pass iteration | [CodeAnalyser.java:203-226]() |
| Instruction Loading | `getInstrs()` | [CodeAnalyser.java:255-274]() |
| Result Caching | `analysed` field with `POISON` guard | [CodeAnalyser.java:86-88]() |

Sources: [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:81-96](), [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:166-239]()

## Stage Characteristics

### Op01: Raw Instruction Graph

Op01 provides a one-to-one mapping from bytecode instructions to `Op01WithProcessedDataAndByteJumps` nodes.

**Key Transformations:**
The `getInstrs()` method creates the initial instruction list by:
1. Inserting a sentinel `NOP` at offset -1. [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:257-257]()
2. Parsing each bytecode instruction via `JVMInstr.find()`. [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:264-264]()
3. Building the instruction sequence in an `ArrayList`. [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:256-256]()

Sources: [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:255-274]()

### Op02: Stack-Aware Instructions

`Op02WithProcessedDataAndRefs` adds stack depth and variable liveness information. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:58-76]()

**Critical Operations:**

| Operation | Method | Location | Purpose |
|-----------|--------|----------|---------|
| Stack Simulation | `populateStackInfo()` | [CodeAnalyser.java:434-434]() | Track stack depth and types at each instruction |
| Exception Insertion | `insertExceptionBlocks()` | [CodeAnalyser.java:415-415]() | Add try-catch structure based on `ExceptionAggregator` |
| JSR Processing | `processJSR()` | [CodeAnalyser.java:444-444]() | Handle legacy subroutines (pre-Java 6) |
| Liveness Analysis | `discoverStorageLiveness()` | [CodeAnalyser.java:461-461]() | Identify variable lifetimes and slot reuse |

**Stack Simulation Details:**
The `StackSim` class tracks stack state. Each `Op02WithProcessedDataAndRefs` node stores:
- `stackConsumed`: List of `StackEntryHolder` objects consumed. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:79-79]()
- `stackProduced`: List of `StackEntryHolder` objects produced. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:80-80]()
- `unconsumedJoinedStack`: Stack state from merging branches. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:81-81]()

Sources: [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:418-470](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:60-117]()

### Op03: SSA Form and Control Flow

Op03 represents the code as a list of `Op03SimpleStatement` objects, which are containers for `Statement` implementations (like `IfStatement` or `WhileStatement`). [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:51-60]()

**Rewriter Sequence:**
1. **SSA Assignment**: `Op03SimpleStatement.assignSSAIdentifiers()` tracks variable versions using `SSAIdentifiers<LValue>`. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:61-61]()
2. **Switch Recognition**: `SwitchReplacer.replaceRawSwitches()` transforms raw bytecode switches into structured ones. [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:517-517]()
3. **Loop Detection**: `LoopIdentifier.identifyLoops1()` identifies back-jumps. [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:681-681]()
4. **Topological Sort**: `Op03Blocks.topologicalSort()` reorders statements to improve structure for obfuscated code. [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:595-595]()

Sources: [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:469-694](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:51-100]()

### Op04: Nested Block Structure

`Op04StructuredStatement` represents the final tree of `StructuredStatement` objects (e.g., `StructuredBlock`, `StructuredIf`). [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java:47-53]()

**The Block Nesting Algorithm:**
The `buildNestedBlocks()` method processes statements sequentially to create hierarchy. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java:460-460]() (Note: Reference to `buildNestedBlocks` is conceptualized in `Op04StructuredStatement` transformation logic).

**Post-Processing Transformers:**
- `LabelledBlockExtractor`: Extract named break/continue targets. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java:518-528]()
- `TryCatchTidier`: Combine adjacent try-catch-finally blocks. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java:541-552]()
- `Inliner`: Merge simple single-statement blocks. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java:554-564]()

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java:460-564](), [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:723-805]()

## Recovery System Architecture

CFR's recovery system attempts up to 10 progressively more aggressive strategies when decompilation fails.

### Recovery Options Hierarchy

**Base Recoveries:**
- `recover0`: Type clash recovery (`RECOVER_TYPECLASHES`) and iterator hints. [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:99-103]()
- `recoverExAgg`: Aggressive exception aggregation (`FORCE_AGGRESSIVE_EXCEPTION_AGG`). [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:105-110]()

**Aggressive Recoveries:**
- `recoverPre1`: Enables `FORCE_TOPSORT` and `AGGRESSIVE_DUFF`. [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:115-125]()
- `recoverIgnoreExceptions`: Drops exception handling entirely (`DROP_EXCEPTIONS`). [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:152-154]()
- `recoverMalformed2a`: Allows malformed switches. [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:156-159]()

Sources: [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:98-161]()

### Recovery Orchestration

The recovery process logic in `CodeAnalyser`:
1. **Initial Attempt**: Calls `getAnalysisOrWrapFail()`. [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:200-200]()
2. **Iteration**: If failed, iterates through recovery passes. [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:203-207]()
3. **Selection**: Prefers successful results over failures, and structured failures over unstructured ones. [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:209-221]()

**Diagram: Recovery Result Selection**
```mermaid
graph TB
    NewResult["New Recovery<br/>Result"] --> BothFailed{Both<br/>Failed?}
    
    BothFailed -->|No| UseNew["Use Successful<br/>Result"]
    BothFailed -->|Yes| CheckNew{New Result<br/>Not Exception?}
    
    CheckNew -->|"Yes, and<br/>Old was"| Replace["Replace<br/>Old Result"]
    CheckNew -->|No| CheckStructure{New Structured<br/>and Old Not?}
    
    CheckStructure -->|Yes| Replace
    CheckStructure -->|No| Keep["Keep<br/>Old Result"]
    
    UseNew --> Store["Store Comments<br/>in Method"]
    Replace --> Store
    Keep --> Store
    Store --> Return["Return Best"]
```
Sources: [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:199-239]()

## Pipeline Invocation

The pipeline is invoked through a clean interface with caching to avoid re-analysis.

**Diagram: Pipeline Invocation Path**
```mermaid
graph LR
    Method["Method.getAnalysedCode"] --> CA["CodeAnalyser.getAnalysis"]
    CA --> Cache{analysed<br/>cached?}
    Cache -->|Yes| Return["Return cached<br/>Op04StructuredStatement"]
    Cache -->|No| Poison["Set analysed = POISON"]
    Poison --> Inner["getAnalysisInner<br/>with recovery"]
    Inner --> Store["Store result<br/>in analysed"]
    Store --> Return
```

**Caching and Recursion Guard:**
`CodeAnalyser.getAnalysis()` checks the `analysed` field. [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:166-167]()
If a method tries to inline itself recursively, it hits the `POISON` sentinel, resulting in a `ConfusedCFRException`. [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:174-176]()

Sources: [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:166-239](), [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:87-88]()

## Summary

The pipeline is a multi-stage transformation process:

| Stage | Input | Output | Key Operation |
|-------|-------|--------|---------------|
| **Op01** | `AttributeCode` | `Op01WithProcessedDataAndByteJumps` | Bytecode parsing |
| **Op02** | `Op01` graph | `Op02WithProcessedDataAndRefs` | Stack simulation |
| **Op03** | `Op02` graph | `Op03SimpleStatement` list | Control flow analysis |
| **Op04** | `Op03` list | `Op04StructuredStatement` tree | Block structuring |

This architecture ensures that each stage handles a specific level of abstraction, from JVM semantics to high-level Java syntax.

Sources: [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:291-694]()

---

# Page: Op01: Raw Bytecode Instructions

# Op01: Raw Bytecode Instructions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/DynamicConstExpression.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/DynamicConstExpression.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/DynamicInfoEvaluation.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/DynamicInfoEvaluation.java)
- [src/org/benf/cfr/reader/bytecode/analysis/stack/StackEntry.java](src/org/benf/cfr/reader/bytecode/analysis/stack/StackEntry.java)
- [src/org/benf/cfr/reader/bytecode/analysis/stack/StackEntryHolder.java](src/org/benf/cfr/reader/bytecode/analysis/stack/StackEntryHolder.java)
- [src/org/benf/cfr/reader/bytecode/opcode/JVMInstr.java](src/org/benf/cfr/reader/bytecode/opcode/JVMInstr.java)
- [src/org/benf/cfr/reader/bytecode/opcode/OperationFactoryDefault.java](src/org/benf/cfr/reader/bytecode/opcode/OperationFactoryDefault.java)
- [src/org/benf/cfr/reader/bytecode/opcode/OperationFactoryDup.java](src/org/benf/cfr/reader/bytecode/opcode/OperationFactoryDup.java)
- [src/org/benf/cfr/reader/bytecode/opcode/OperationFactoryDup2.java](src/org/benf/cfr/reader/bytecode/opcode/OperationFactoryDup2.java)
- [src/org/benf/cfr/reader/bytecode/opcode/OperationFactoryDup2X1.java](src/org/benf/cfr/reader/bytecode/opcode/OperationFactoryDup2X1.java)
- [src/org/benf/cfr/reader/bytecode/opcode/OperationFactoryDup2X2.java](src/org/benf/cfr/reader/bytecode/opcode/OperationFactoryDup2X2.java)
- [src/org/benf/cfr/reader/bytecode/opcode/OperationFactoryDupBase.java](src/org/benf/cfr/reader/bytecode/opcode/OperationFactoryDupBase.java)
- [src/org/benf/cfr/reader/bytecode/opcode/OperationFactoryDupX1.java](src/org/benf/cfr/reader/bytecode/opcode/OperationFactoryDupX1.java)
- [src/org/benf/cfr/reader/bytecode/opcode/OperationFactoryDupX2.java](src/org/benf/cfr/reader/bytecode/opcode/OperationFactoryDupX2.java)
- [src/org/benf/cfr/reader/bytecode/opcode/OperationFactoryPop2.java](src/org/benf/cfr/reader/bytecode/opcode/OperationFactoryPop2.java)
- [src/org/benf/cfr/reader/bytecode/opcode/OperationFactorySwap.java](src/org/benf/cfr/reader/bytecode/opcode/OperationFactorySwap.java)
- [src/org/benf/cfr/reader/entities/exceptions/ExceptionAggregator.java](src/org/benf/cfr/reader/entities/exceptions/ExceptionAggregator.java)
- [src/org/benf/cfr/reader/entities/exceptions/ExceptionGroup.java](src/org/benf/cfr/reader/entities/exceptions/ExceptionGroup.java)
- [src/org/benf/cfr/reader/entities/exceptions/ExceptionTableEntry.java](src/org/benf/cfr/reader/entities/exceptions/ExceptionTableEntry.java)
- [src/org/benf/cfr/reader/entities/exceptions/IntervalCount.java](src/org/benf/cfr/reader/entities/exceptions/IntervalCount.java)
- [src/org/benf/cfr/reader/entities/exceptions/IntervalOverlapper.java](src/org/benf/cfr/reader/entities/exceptions/IntervalOverlapper.java)
- [src/org/benf/cfr/reader/util/bytestream/AbstractBackedByteData.java](src/org/benf/cfr/reader/util/bytestream/AbstractBackedByteData.java)
- [src/org/benf/cfr/reader/util/bytestream/BaseByteData.java](src/org/benf/cfr/reader/util/bytestream/BaseByteData.java)
- [src/org/benf/cfr/reader/util/bytestream/ByteData.java](src/org/benf/cfr/reader/util/bytestream/ByteData.java)
- [src/org/benf/cfr/reader/util/bytestream/OffsetBackedByteData.java](src/org/benf/cfr/reader/util/bytestream/OffsetBackedByteData.java)
- [src/org/benf/cfr/reader/util/bytestream/OffsettingBackedByteData.java](src/org/benf/cfr/reader/util/bytestream/OffsettingBackedByteData.java)

</details>



## Purpose and Scope

The Op01 stage is the first phase in CFR's four-stage bytecode transformation pipeline. It parses raw JVM bytecode from the `AttributeCode` class file attribute into a structured graph of instruction objects. This stage performs minimal interpretation—it simply decodes bytecode opcodes into `JVMInstr` objects and establishes the initial control flow graph based on jump instructions.

For information about subsequent transformation stages, see [Op02: Stack Analysis and Exception Handling](), [Op03: SSA Form and Control Flow](), and [Op04: Structured Code Generation](). For the overall pipeline architecture, see [Pipeline Overview]().

## Input and Output

**Input:**
- `AttributeCode` object containing raw bytecode as a byte array.
- `ConstantPool` for resolving constant pool references [src/org/benf/cfr/reader/bytecode/opcode/JVMInstr.java:9]().
- Maximum stack size and local variable count metadata.

**Output:**
- `List<Op01WithProcessedDataAndByteJumps>` - a sequential list of instruction wrappers [src/org/benf/cfr/reader/entities/exceptions/ExceptionAggregator.java:24]().
- Each instruction knows its byte offset, instruction length, and potential jump targets.
- A control flow graph where each instruction has source/target relationships.

```mermaid
graph LR
    AttributeCode["AttributeCode<br/>(Raw Bytecode)"]
    RawBytes["byte[] rawData<br/>Instruction Stream"]
    JVMInstr["JVMInstr Enum<br/>Opcode Decoder"]
    Op01["Op01WithProcessedDataAndByteJumps<br/>Instruction + Metadata"]
    ControlFlow["Control Flow Graph<br/>sources/targets"]
    
    AttributeCode --> RawBytes
    RawBytes --> JVMInstr
    JVMInstr --> Op01
    Op01 --> ControlFlow
    
    style Op01 stroke-dasharray: 5 5
```

**Diagram: Op01 Input/Output Flow**

Sources: [src/org/benf/cfr/reader/bytecode/opcode/JVMInstr.java:18-113](), [src/org/benf/cfr/reader/entities/exceptions/ExceptionAggregator.java:20-27]()

## Bytecode Parsing Process

The parsing process sequentially reads raw bytecode and decodes each instruction using the `JVMInstr` enum definitions.

```mermaid
graph TD
    Start["Start: offset = 0"]
    ReadByte["Read opcode byte at current offset"]
    FindInstr["JVMInstr lookup"]
    CreateOp01["OperationFactory.createOperation()"]
    GetLength["op.getInstructionLength()"]
    AddToList["Add to instrs list"]
    Advance["offset += length"]
    CheckEnd{"offset < codeLength?"}
    Done["Return List<Op01...>"]
    
    Start --> ReadByte
    ReadByte --> FindInstr
    FindInstr --> CreateOp01
    CreateOp01 --> GetLength
    GetLength --> AddToList
    AddToList --> Advance
    Advance --> CheckEnd
    CheckEnd -->|Yes| ReadByte
    CheckEnd -->|No| Done
```

**Diagram: Bytecode Parsing Algorithm**

### Key Parsing Steps

1. **Sequential Decode**: For each byte offset, the system identifies the instruction type. The `JVMInstr` enum provides the metadata for all standard opcodes [src/org/benf/cfr/reader/bytecode/opcode/JVMInstr.java:18-113]().
2. **Operation Creation**: Specialized factories like `OperationFactoryDefault` or `OperationFactorySwap` construct the `Op01WithProcessedDataAndByteJumps` object [src/org/benf/cfr/reader/bytecode/opcode/OperationFactorySwap.java:24-26]().
3. **Variable-Length Instructions**: Instructions like `tableswitch` and `lookupswitch` have variable padding and data. The `getInstructionLength()` method on the resulting `Op01` object determines how far to advance the byte stream [src/org/benf/cfr/reader/entities/exceptions/ExceptionAggregator.java:109]().

Sources: [src/org/benf/cfr/reader/bytecode/opcode/JVMInstr.java:18-113](), [src/org/benf/cfr/reader/bytecode/opcode/OperationFactorySwap.java:24-27](), [src/org/benf/cfr/reader/entities/exceptions/ExceptionAggregator.java:103-109]()

## Instruction Graph Construction

After parsing all instructions, CFR builds a control flow graph by resolving jump targets and mapping byte offsets to list indices.

### Lookup Table Construction

Two bidirectional lookup tables are built to convert between byte offsets and instruction indices:
- `lutByOffset`: Maps byte offset (e.g., from a `goto` target) to the index in the instruction list [src/org/benf/cfr/reader/entities/exceptions/ExceptionAggregator.java:23]().
- `lutByIdx`: Maps list index back to the original byte offset [src/org/benf/cfr/reader/entities/exceptions/ExceptionGroup.java:58]().

These tables are essential for resolving jumps and identifying the boundaries of try-catch blocks defined in the `ExceptionTableEntry` [src/org/benf/cfr/reader/entities/exceptions/ExceptionTableEntry.java:17-19]().

### Jump Resolution

For each instruction, CFR determines its control flow targets. While simple instructions like `AALOAD` just fall through [src/org/benf/cfr/reader/bytecode/opcode/JVMInstr.java:21](), branching instructions like `IFEQ` or `GOTO` result in multiple or non-sequential targets.

| Instruction Type | Behavior | Example |
|-----------------|----------|---------|
| Sequential | Falls through to next | `AALOAD`, `IADD` [src/org/benf/cfr/reader/bytecode/opcode/JVMInstr.java:21]() |
| Branch | Jumps to offset | `GOTO`, `IFEQ` |
| Switch | Multiple targets | `TABLESWITCH`, `LOOKUPSWITCH` |
| Terminal | No successors | `ARETURN`, `ATHROW` [src/org/benf/cfr/reader/bytecode/opcode/JVMInstr.java:31,39]() |

Sources: [src/org/benf/cfr/reader/entities/exceptions/ExceptionAggregator.java:104-106](), [src/org/benf/cfr/reader/entities/exceptions/ExceptionTableEntry.java:64-74](), [src/org/benf/cfr/reader/bytecode/opcode/JVMInstr.java:21-39]()

## Handling Illegal Bytecode

Some obfuscated or invalid bytecode contains jumps to **intra-instruction offsets**—byte positions in the middle of an instruction. CFR handles this by validating that jump targets align with instruction boundaries in the `lutByOffset` [src/org/benf/cfr/reader/entities/exceptions/ExceptionAggregator.java:104-105](). If a target is missing from the lookup table, it indicates an illegal jump or an obfuscation technique.

Sources: [src/org/benf/cfr/reader/entities/exceptions/ExceptionAggregator.java:103-106]()

## Data Structures

### JVMInstr Enum
The `JVMInstr` enum defines the behavior of all JVM opcodes, including their stack delta, immediate argument length, and the factory used to create their representation [src/org/benf/cfr/reader/bytecode/opcode/JVMInstr.java:18-87]().

### Exception Handling Metadata
During Op01, the exception table is parsed into `ExceptionTableEntry` objects [src/org/benf/cfr/reader/entities/exceptions/ExceptionTableEntry.java:11](). These entries define the `from`, `to`, and `handler` offsets [src/org/benf/cfr/reader/entities/exceptions/ExceptionTableEntry.java:17-19]().
- **Aggregation**: `ExceptionAggregator` merges contiguous exception ranges that point to the same handler [src/org/benf/cfr/reader/entities/exceptions/ExceptionAggregator.java:46-78]().
- **Overlaps**: `IntervalOverlapper` handles complex cases where exception ranges overlap or are nested [src/org/benf/cfr/reader/entities/exceptions/IntervalOverlapper.java:9-15]().

```mermaid
classDiagram
    class JVMInstr {
        <<enumeration>>
        AALOAD
        ARETURN
        ATHROW
        GOTO
    }
    class ExceptionTableEntry {
        int bytecode_index_from
        int bytecode_index_to
        int bytecode_index_handler
        getCatchType(ConstantPool)
    }
    class ExceptionGroup {
        List~Entry~ entries
        BlockIdentifier tryBlockIdentifier
    }
    ExceptionGroup "1" *-- "many" ExceptionTableEntry : aggregates
```

**Diagram: Instruction and Exception Entities**

Sources: [src/org/benf/cfr/reader/bytecode/opcode/JVMInstr.java:18-87](), [src/org/benf/cfr/reader/entities/exceptions/ExceptionTableEntry.java:11-42](), [src/org/benf/cfr/reader/entities/exceptions/ExceptionGroup.java:18-31]()

## Integration with Op02

At the end of Op01, the instruction list is prepared for Op02, where stack simulation begins. A key bridge is the `getStackDelta` method, which calculates how an instruction modifies the stack based on its current state [src/org/benf/cfr/reader/bytecode/opcode/OperationFactoryDup2X1.java:15-16]().

The transition involves:
1. Converting `Op01WithProcessedDataAndByteJumps` into `Op02` objects.
2. Initializing `StackSim` to track stack types [src/org/benf/cfr/reader/bytecode/opcode/OperationFactorySwap.java:17]().
3. Resolving exception handlers into the control flow graph using the `ExceptionGroup` and `ExceptionTableEntry` data [src/org/benf/cfr/reader/entities/exceptions/ExceptionGroup.java:27-39]().

Sources: [src/org/benf/cfr/reader/bytecode/opcode/OperationFactoryDup2X1.java:15-31](), [src/org/benf/cfr/reader/bytecode/opcode/OperationFactorySwap.java:15-21](), [src/org/benf/cfr/reader/entities/exceptions/ExceptionGroup.java:27-39]()

---

# Page: Op02: Stack Analysis and Exception Handling

# Op02: Stack Analysis and Exception Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java](src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/ControlFlowIntDiv0Exception.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/ControlFlowIntDiv0Exception.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/ControlFlowNullException.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/ControlFlowNullException.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/ControlFlowNumericObf.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/ControlFlowNumericObf.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/Op02Obf.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/Op02Obf.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/SimpleControlFlowBase.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/SimpleControlFlowBase.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op03obf/Op03Obf.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op03obf/Op03Obf.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/Op02RedundantStoreRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/Op02RedundantStoreRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java](src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java)
- [src/org/benf/cfr/reader/bytecode/opcode/JVMInstr.java](src/org/benf/cfr/reader/bytecode/opcode/JVMInstr.java)
- [src/org/benf/cfr/reader/entities/ClassFile.java](src/org/benf/cfr/reader/entities/ClassFile.java)
- [src/org/benf/cfr/reader/entities/Method.java](src/org/benf/cfr/reader/entities/Method.java)
- [src/org/benf/cfr/reader/entities/exceptions/ExceptionAggregator.java](src/org/benf/cfr/reader/entities/exceptions/ExceptionAggregator.java)
- [src/org/benf/cfr/reader/entities/exceptions/ExceptionGroup.java](src/org/benf/cfr/reader/entities/exceptions/ExceptionGroup.java)
- [src/org/benf/cfr/reader/entities/exceptions/ExceptionTableEntry.java](src/org/benf/cfr/reader/entities/exceptions/ExceptionTableEntry.java)
- [src/org/benf/cfr/reader/entities/exceptions/IntervalCount.java](src/org/benf/cfr/reader/entities/exceptions/IntervalCount.java)
- [src/org/benf/cfr/reader/entities/exceptions/IntervalOverlapper.java](src/org/benf/cfr/reader/entities/exceptions/IntervalOverlapper.java)

</details>



## Purpose and Scope

This document describes the Op02 stage of CFR's bytecode transformation pipeline, which performs stack simulation, exception block insertion, JSR subroutine processing, and variable liveness analysis. Op02 takes the raw instruction graph from [Op01: Raw Bytecode Instructions]() and enriches it with data flow information needed for higher-level transformations in [Op03: SSA Form and Control Flow]().

The primary implementation of this stage resides in `Op02WithProcessedDataAndRefs` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:58]().

## Op02 Transformation Overview

The Op02 stage is responsible for converting the simple instruction-level graph from Op01 into a data-flow-aware representation. This stage establishes how data moves through the program via the JVM stack and local variable slots.

**Diagram: Op02 Transformation Pipeline**

```mermaid
graph TB
    subgraph "Input: Op01"
        Op01["Op01WithProcessedDataAndByteJumps<br/>Basic instruction graph"]
    end
    
    subgraph "Op02 Transformation Stages"
        CreateOp02["createOp2()<br/>Create Op02WithProcessedDataAndRefs"]
        LinkGraph["Link sources/targets<br/>Build control flow graph"]
        InsertExc["insertExceptionBlocks()<br/>Insert try/catch blocks"]
        PopulateStack["populateStackInfo()<br/>Stack simulation"]
        ProcessJSR["processJSR()<br/>Handle subroutines"]
        DiscoverLiveness["discoverStorageLiveness()<br/>Variable slot analysis"]
    end
    
    subgraph "Output: Op02"
        Op02["Op02WithProcessedDataAndRefs<br/>Stack + exception aware"]
    end
    
    Op01 --> CreateOp02
    CreateOp02 --> LinkGraph
    LinkGraph --> InsertExc
    InsertExc --> PopulateStack
    PopulateStack --> ProcessJSR
    ProcessJSR --> DiscoverLiveness
    DiscoverLiveness --> Op02
```

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:58-118]()

## Core Data Structures

### Op02WithProcessedDataAndRefs

The `Op02WithProcessedDataAndRefs` class represents a single instruction with enriched metadata about stack usage, exception handling, and variable access.

**Diagram: Op02 Entity Map**

```mermaid
graph LR
    subgraph "Op02WithProcessedDataAndRefs"
        Index["InstrIndex index"]
        Instr["JVMInstr instr"]
        CPEntries["ConstantPoolEntry[] cpEntries"]
        
        subgraph "Control Flow"
            Sources["List sources"]
            Targets["List targets"]
        end
        
        subgraph "Stack Tracking"
            StackDepth["stackDepthBeforeExecution"]
            Consumed["List stackConsumed"]
            Produced["List stackProduced"]
            UnconsumedStack["StackSim unconsumedJoinedStack"]
        end
        
        subgraph "Exception Context"
            BlockIds["List containedInTheseBlocks"]
            ExcGroups["List exceptionGroups"]
            CatchGroups["List catchExceptionGroups"]
        end
        
        subgraph "Variable Tracking"
            SSASlots["SSAIdentifiers ssaIdentifiers"]
            LocalVars["Map localVariablesBySlot"]
        end
    end
```

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:61-85]()

## Stack Simulation

Stack simulation tracks how data flows through the JVM operand stack. Each instruction consumes and produces stack entries, and CFR tracks these to understand data dependencies.

**Diagram: Stack Simulation via populateStackInfo**

```mermaid
graph TB
    subgraph "Stack Simulation Logic"
        Start["Start with initial StackSim"]
        
        subgraph "Per-Instruction Processing"
            GetDelta["JVMInstr.getStackDelta()"]
            CheckMerge{"Already visited?"}
            ApplyChange["StackSim.getChange()"]
            MergeStacks["Merge stack entries"]
            QueueTargets["Queue target instructions"]
        end
        
        Start --> GetDelta
        GetDelta --> CheckMerge
        CheckMerge -->|"No"| ApplyChange
        CheckMerge -->|"Yes"| MergeStacks
        ApplyChange --> QueueTargets
        MergeStacks --> QueueTargets
    end
    
    subgraph "Stack Entry Entities"
        StackEntry["StackEntry"]
        InferredType["InferredJavaType"]
        StackEntryHolder["StackEntryHolder"]
        
        StackEntry --> InferredType
        StackEntry --> StackEntryHolder
    end
```

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:112-118](), [src/org/benf/cfr/reader/bytecode/opcode/JVMInstr.java:18-87]()

### Stack Merge Points

When multiple control flow paths converge, the stacks must be merged. The JVM requires stack depths to match at merge points. The field `unconsumedJoinedStack` handles cases where a merge point doesn't consume all stack entries, preserving information about stack entries that existed before the paths diverged [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:81]().

## Exception Block Insertion

Exception handling is represented by exception table entries. Op02 converts these into explicit control flow by inserting special "catch" blocks.

**Diagram: Exception Processing Flow**

```mermaid
graph TB
    subgraph "Exception Table Processing"
        ExcTable["ExceptionTableEntry"]
        ExcAgg["ExceptionAggregator"]
        
        subgraph "Exception Aggregation"
            Ranges["Identify bytecodeIndexFrom to bytecodeIndexTo"]
            Overlap["IntervalOverlapper: Handle overlapping handlers"]
            Prune["ExceptionGroup.removeSynchronisedHandlers()"]
        end
        
        ExcTable --> ExcAgg
        ExcAgg --> Ranges
        Ranges --> Overlap
        Overlap --> Prune
    end
    
    subgraph "Block Insertion"
        Prune --> InsertBlocks["Op02WithProcessedDataAndRefs.insertExceptionBlocks()"]
        
        subgraph "Insertion Process"
            FakeCatch["Create JVMInstr.FAKE_CATCH nodes"]
            LinkCatch["Link to handler bytecodeIndexHandler"]
            TagInstructions["Tag with BlockIdentifier"]
        end
        
        InsertBlocks --> FakeCatch
        FakeCatch --> LinkCatch
        LinkCatch --> TagInstructions
    end
```

Sources: [src/org/benf/cfr/reader/entities/exceptions/ExceptionAggregator.java:20-27](), [src/org/benf/cfr/reader/entities/exceptions/ExceptionTableEntry.java:11-22](), [src/org/benf/cfr/reader/entities/exceptions/ExceptionGroup.java:18-31](), [src/org/benf/cfr/reader/entities/exceptions/IntervalOverlapper.java:9-15]()

### ExceptionAggregator and IntervalOverlapper

The `ExceptionAggregator` processes entries and determines coverage ranges [src/org/benf/cfr/reader/entities/exceptions/ExceptionAggregator.java:20](). The `IntervalOverlapper` specifically handles cases where exception ranges overlap or are nested, splitting them into discrete non-overlapping segments if necessary [src/org/benf/cfr/reader/entities/exceptions/IntervalOverlapper.java:37-62]().

## JSR Processing

JSR (Jump to Subroutine) and RET are deprecated instructions used for `finally` blocks in older Java versions. CFR handles these by cloning subroutine code for each call site [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:1631]().

## Variable Liveness Discovery

Variable liveness analysis determines when local variable slots are in use. This is critical for variable naming and scope determination.

**Diagram: Liveness Analysis Components**

```mermaid
graph TB
    subgraph "discoverStorageLiveness"
        Collect["Scan JVMInstr: ALOAD, ASTORE, IINC"]
        Ranges["ExceptionGroup coverage"]
        Reuse["Slot reuse detection"]
        Idents["Assign Ident to Slot"]
    end
    
    subgraph "Code Entities"
        Slot["Slot"]
        Ident["Ident"]
        VariableFactory["VariableFactory"]
        VariableNamer["VariableNamerDefault"]
    end
    
    Collect --> Ranges
    Ranges --> Reuse
    Reuse --> Idents
    Idents --> VariableFactory
```

Sources: [src/org/benf/cfr/reader/bytecode/analysis/variables/Slot.java](), [src/org/benf/cfr/reader/bytecode/analysis/variables/Ident.java](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:84-85]()

### Slot Reuse and Redundant Stores

The JVM reuses local variable slots when lifetimes don't overlap. CFR detects these to assign different logical names to the same slot. Additionally, `Op02RedundantStoreRewriter` identifies stores that are immediately overwritten without an intervening load or branch, replacing them with `JVMInstr.NOP` or `JVMInstr.SWAP` to simplify the graph [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/Op02RedundantStoreRewriter.java:54-137]().

## Obfuscation Handling in Op02

Op02 includes specific rewriters to detect and remove common obfuscation patterns:

*   **ControlFlowIntDiv0Exception**: Detects `idiv` by zero used as a convoluted jump [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/Op02Obf.java:12]().
*   **ControlFlowNullException**: Detects intentional NullPointerExceptions used for control flow [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/Op02Obf.java:13]().
*   **ControlFlowNumericObf**: Removes arithmetic obfuscation [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/Op02Obf.java:16]().

## Summary Table: Key Op02 Components

| Component | Role |
| :--- | :--- |
| `Op02WithProcessedDataAndRefs` | Main instruction representation for this stage [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:58](). |
| `ExceptionAggregator` | Groups raw exception table entries into logical groups [src/org/benf/cfr/reader/entities/exceptions/ExceptionAggregator.java:20](). |
| `StackSim` | Simulates the JVM operand stack state [src/org/benf/cfr/reader/bytecode/analysis/stack/StackSim.java](). |
| `Op02RedundantStoreRewriter` | Simplifies the graph by removing unnecessary local variable stores [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/Op02RedundantStoreRewriter.java:16](). |
| `Op02Obf` | Entry point for Op02-level de-obfuscation [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/Op02Obf.java:10](). |

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:58](), [src/org/benf/cfr/reader/entities/exceptions/ExceptionAggregator.java:20](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/Op02RedundantStoreRewriter.java:16](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/Op02Obf.java:10]()

---

# Page: Op03: SSA Form and Control Flow

# Op03: SSA Form and Control Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/BytecodeMeta.java](src/org/benf/cfr/reader/bytecode/BytecodeMeta.java)
- [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java](src/org/benf/cfr/reader/bytecode/CodeAnalyser.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecovery.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecovery.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryImpl.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryImpl.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryNone.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryNone.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Cleaner.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Cleaner.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/CompareByIndex.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/CompareByIndex.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/InlineDeAssigner.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/InlineDeAssigner.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LValueProp.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LValueProp.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LValuePropSimple.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LValuePropSimple.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Misc.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Misc.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Op03Rewriters.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Op03Rewriters.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/RedundantPatternSwitchExceptions.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/RedundantPatternSwitchExceptions.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/RemoveDeterministicJumps.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/RemoveDeterministicJumps.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/StaticInstanceCondenser.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/StaticInstanceCondenser.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/rewriters/AccountingRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/parse/rewriters/AccountingRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/JSRCallStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/JSRCallStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/JSRRetStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/JSRRetStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/ReturnNothingStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/ReturnNothingStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/ReturnValueStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/ReturnValueStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/ThrowStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/ThrowStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/LValueAssignmentAndAliasCondenser.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/LValueAssignmentAndAliasCondenser.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/LValueAssignmentExpressionRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/LValueAssignmentExpressionRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/LValueRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/LValueRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/SSAIdent.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/SSAIdent.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/SSAIdentifierFactory.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/SSAIdentifierFactory.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/SSAIdentifiers.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/SSAIdentifiers.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/PeerTries.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/PeerTries.java)
- [src/org/benf/cfr/reader/util/DecompilerComment.java](src/org/benf/cfr/reader/util/DecompilerComment.java)
- [src/org/benf/cfr/reader/util/DecompilerComments.java](src/org/benf/cfr/reader/util/DecompilerComments.java)
- [src/org/benf/cfr/reader/util/collections/UniqueSeenQueue.java](src/org/benf/cfr/reader/util/collections/UniqueSeenQueue.java)
- [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java](src/org/benf/cfr/reader/util/getopt/OptionsImpl.java)

</details>



## Purpose and Scope

The Op03 stage is the third phase in CFR's bytecode transformation pipeline, where the decompiler converts the linear sequence of `Op02WithProcessedDataAndRefs` statements into `Op03SimpleStatement` objects with control flow analysis. This stage performs two critical tasks:

1. **SSA Identifier Assignment**: Assigns Static Single Assignment (SSA) identifiers to local variables and stack entries, enabling precise data flow tracking.
2. **Control Flow Recognition**: Identifies and restructures high-level control flow patterns (loops, switches, conditionals, finally blocks) from raw bytecode jumps.

For information about the preceding stack analysis stage, see [Op02: Stack Analysis and Exception Handling](). For information about the subsequent structured code generation, see [Op04: Structured Code Generation](). For the overall pipeline architecture, see [Pipeline Overview]().

Sources: [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:498-515](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:51-100]()

---

## Op03SimpleStatement Structure

The `Op03SimpleStatement` class represents a single statement in SSA form with control flow metadata. Each statement maintains both graph connectivity (sources/targets) and linear ordering (linearlyPrevious/linearlyNext).

### Core Components

```mermaid
graph TB
    subgraph "Op03SimpleStatement"
        Statement["containedStatement<br/>(Statement)"]
        SSA["ssaIdentifiers<br/>(SSAIdentifiers&lt;LValue&gt;)"]
        Index["index<br/>(InstrIndex)"]
        
        subgraph "Graph Structure"
            Sources["sources<br/>List&lt;Op03SimpleStatement&gt;"]
            Targets["targets<br/>List&lt;Op03SimpleStatement&gt;"]
        end
        
        subgraph "Linear Structure"
            LinPrev["linearlyPrevious"]
            LinNext["linearlyNext"]
        end
        
        subgraph "Block Membership"
            ContainedIn["containedInBlocks<br/>Set&lt;BlockIdentifier&gt;"]
            FirstIn["firstStatementInThisBlock"]
            ThisComp["thisComparisonBlock"]
        end
    end
```

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:51-100]()

### Statement Container Interface

`Op03SimpleStatement` implements `StatementContainer<Statement>`, providing methods to:
- Access and replace the contained statement.
- Manage SSA identifiers.
- Track block membership.
- Handle graph manipulation (add/remove sources and targets).

Key methods:
- `nopOut()`: Converts statement to NOP and rewires graph [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:171-202]().
- `replaceStatement(Statement newStatement)`: Updates the contained instruction and sets its container [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:160-163]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:51-158]()

---

## SSA Identifier Assignment

Static Single Assignment (SSA) form is established by assigning unique identifiers to each variable definition, ensuring each variable is assigned exactly once. This enables precise data flow analysis and is essential for subsequent optimization passes like `LValueAssignmentAndAliasCondenser`.

### SSA Assignment Algorithm

```mermaid
graph TD
    Start["assignSSAIdentifiers<br/>(static method)"]
    Factory["Create SSAIdentifierFactory"]
    InitIdents["Build initialSSAValues<br/>(method parameters)"]
    
    CollectMut["For each statement:<br/>collectLocallyMutatedVariables"]
    
    Queue["UniqueSeenQueue<br/>(worklist algorithm)"]
    Entry["Start with entry statement"]
    
    Process["Process statement:<br/>Merge SSA from sources"]
    Changed{SSA<br/>Changed?}
    EnqueueTargets["Enqueue all targets"]
    NextStmt["Get next statement"]
    
    Done["SSA assignment complete"]
    
    Start --> Factory
    Factory --> InitIdents
    InitIdents --> CollectMut
    CollectMut --> Queue
    Queue --> Entry
    Entry --> Process
    Process --> Changed
    Changed -->|Yes| EnqueueTargets
    Changed -->|No| NextStmt
    EnqueueTargets --> NextStmt
    NextStmt -->|More statements| Process
    NextStmt -->|Queue empty| Done
```

**Implementation Details:**

1. **Initialization Phase**:
   - Create `SSAIdentifierFactory` to generate unique identifiers.
   - Initialize SSA identifiers for method parameters.
   - Build initial `SSAIdentifiers` object with parameter mappings.

2. **Propagation Phase**:
   - Uses a worklist algorithm with `UniqueSeenQueue`.
   - For each statement, merge SSA identifiers from all source statements using `SSAIdentifiers.mergeWith` [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/SSAIdentifiers.java:48-74]().
   - If SSA identifiers change, enqueue all target statements.
   - Continue until no changes occur (fixed point).

### SSA Identifier Structure

The `SSAIdentifiers<LValue>` class maintains a mapping from `LValue` (like `LocalVariable` or `StackSSALabel`) to `SSAIdent`:

```mermaid
graph LR
    SSAIdentifiers["SSAIdentifiers&lt;LValue&gt;"]
    LocalVar1["LocalVariable slot=0"]
    LocalVar2["LocalVariable slot=1"]
    StackLabel["StackSSALabel"]
    
    Ident1["SSAIdent version=1"]
    Ident2["SSAIdent version=2"]
    Ident3["SSAIdent version=1"]
    
    SSAIdentifiers -->|maps| LocalVar1
    SSAIdentifiers -->|maps| LocalVar2
    SSAIdentifiers -->|maps| StackLabel
    LocalVar1 --> Ident1
    LocalVar2 --> Ident2
    StackLabel --> Ident3
```

Sources: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/SSAIdentifiers.java:10-46](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:61-82]()

---

## Control Flow Rewriters

After SSA assignment, CFR applies a series of specialized rewriters that recognize and transform control flow patterns. These rewriters convert raw jumps and branches into structured control flow constructs.

### Rewriter Execution Order

```mermaid
graph TD
    SSA["assignSSAIdentifiers"]
    
    subgraph "Switch Analysis"
        RawSwitch["SwitchReplacer.replaceRawSwitches"]
    end
    
    subgraph "Exception Handling"
        Finally["FinalAnalyzer.identifyFinally"]
    end
    
    Loop["LoopIdentifier.identifyLoops1"]
    
    Cond["ConditionalRewriter.identifyNonjumpingConditionals"]
    
    TopSort["Op03Blocks.doTopSort<br/>(Topological Sort)"]
    
    SSA --> RawSwitch
    RawSwitch --> Finally
    Finally --> Loop
    Loop --> Cond
    Cond --> TopSort
```

Sources: [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:515-681](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:61-98]()

---

## Loop Identification

The `LoopIdentifier` class identifies loop constructs by detecting back-jumps (jumps to earlier statements) and determining their loop type (while, do-while, or unconditional).

### Loop Detection Algorithm

**While Loop Detection**:
- Detects an `IfStatement` that acts as a guard for a block of code [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java:63]().
- Verifies that the back-jump target corresponds to the condition check.

**Loop Overlap Handling**:
- Detects when loop ranges overlap but aren't properly nested [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java:89-134]().
- `fixLoopOverlaps` extends loop blocks to encompass overlapping segments, ensuring correct nesting for Op04.

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java:41-82](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Misc.java:87-108]()

---

## Switch Statement Restructuring

The `SwitchReplacer` transforms `RawSwitchStatement` objects (representing bytecode switch instructions) into structured `SwitchStatement` and `CaseStatement` objects.

### Switch Replacement Process

```mermaid
graph TD
    Start["replaceRawSwitches"]
    
    FindRaw["Find all RawSwitchStatement instances"]
    
    ForEachSwitch["For each raw switch"]
    
    CreateBlock["Create switch BlockIdentifier"]
    CreateCases["Create CaseStatement for each target"]
    InjectCases["Inject case statements into statement list"]
    
    Sort["Sort statements by index<br/>(cases now in proper position)"]
    
    Contiguity["examineSwitchContiguity"]
    
    MoveJumps["moveJumpsToCaseStatements<br/>(redirect jumps to case labels)"]
    
    Start --> FindRaw
    FindRaw --> ForEachSwitch
    ForEachSwitch --> CreateBlock
    CreateBlock --> CreateCases
    CreateCases --> InjectCases
    InjectCases --> ForEachSwitch
    ForEachSwitch -->|All processed| Sort
    Sort --> Contiguity
    Contiguity --> MoveJumps
```

**Contiguity Analysis**:
- `examineSwitchContiguity` determines the range of statements belonging to each case [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:94]().
- It identifies common break targets where all cases converge.

**Duff's Device Handling**:
- `rewriteDuff` handles cases where control flow jumps into the middle of a switch block from outside or between cases [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:107-118]().
- This is common in obfuscated code or specific hand-optimized bytecode.

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:61-120]()

---

## Finally Block Analysis

The `FinalAnalyzer` identifies and extracts finally blocks using graph isomorphism detection. This is necessary because the JVM has no explicit `finally` instruction; finally code is duplicated at every exit point of a `try` block.

### Finally Detection Algorithm

```mermaid
graph TB
    Start["identifyFinally"]
    
    FindThrowable["Find catch blocks for Throwable<br/>(potential finally catch)"]
    
    BuildBody["FinallyCatchBody.build<br/>(extract finally code from catch)"]
    
    GraphHelper["Create FinallyGraphHelper<br/>(template for matching)"]
    
    PeerTries["Create PeerTries<br/>(find related try blocks)"]
    
    MatchOne["identifyFinally2<br/>(match against template)"]
    
    CheckCount{Multiple<br/>matches?}
    
    Unlink["Unlink finally catches from tries"]
    Extract["Extract exemplar finally body"]
    
    Start --> FindThrowable
    FindThrowable --> BuildBody
    BuildBody --> GraphHelper
    GraphHelper --> PeerTries
    PeerTries --> MatchOne
    MatchOne --> CheckCount
    CheckCount -->|Yes| Unlink
    Unlink --> Extract
```

**Key Implementation Details:**
- **PeerTries**: Identifies all `try` blocks that appear to share the same finally logic [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/PeerTries.java:1-20]().
- **Graph Isomorphism**: `FinallyGraphHelper` uses a DFS-based approach to verify that duplicated code blocks are structurally identical to the catch-all handler [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java:32-84]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:37-117](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/FinallyRewriter.java:1-25]()

---

## Topological Sorting

When normal control flow analysis fails (often due to obfuscation), CFR can reorder statements using topological sorting in `Op03Blocks`.

### Topological Sort Process

```mermaid
graph TD
    Start["Op03Blocks.doTopSort"]
    
    AllBlocks["Identify all Block3 instances"]
    
    Ready["Set of blocks with 0 sources"]
    
    Emit["Emit next ready block"]
    
    Update["Remove block as source from targets"]
    
    Heuristic["apply0TargetBlockHeuristic<br/>(Handle return/throw blocks)"]
    
    Start --> AllBlocks
    AllBlocks --> Ready
    Ready --> Emit
    Emit --> Update
    Update --> Ready
    Ready -->|No ready blocks| Heuristic
```

**Heuristics**:
- **Zero Target Heuristic**: Ensures blocks with no outgoing edges (like `return` or `throw`) are placed after their logical sources [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java:125-141]().
- **Loop Handling**: If no blocks are ready (indicating a cycle), the sorter forces an emission to break the cycle [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java:61-66]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java:34-123]()

---

## Utility Classes

| Class | Purpose |
| :--- | :--- |
| `Cleaner` | Removes unreachable code and re-indexes statements after graph modifications [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Cleaner.java:4-22](). |
| `Misc` | Provides predicates like `HasBackJump` and `IsForwardJumpTo` for graph traversal [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Misc.java:60-108](). |
| `CompareByIndex` | Sorts statements based on their `InstrIndex`, essential for linearizing the graph [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/CompareByIndex.java:5-10](). |
| `LValueAssignmentAndAliasCondenser` | Performs SSA-based variable inlining and alias removal [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/LValueAssignmentAndAliasCondenser.java:31-68](). |

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Cleaner.java](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Misc.java](), [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/LValueAssignmentAndAliasCondenser.java]()

---

# Page: Op04: Structured Code Generation

# Op04: Structured Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java](src/org/benf/cfr/reader/bytecode/CodeAnalyser.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalCondenser.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalCondenser.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/InstanceofMatchTidyingRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/InstanceofMatchTidyingRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/InstanceOfExpressionDefining.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/InstanceOfExpressionDefining.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/AbstractLValueScopeDiscoverer.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/AbstractLValueScopeDiscoverer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LValueScopeDiscoverImpl.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LValueScopeDiscoverImpl.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LValueScopeDiscoverer.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LValueScopeDiscoverer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LocalClassScopeDiscoverImpl.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LocalClassScopeDiscoverImpl.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/ScopeDiscoverInfoCache.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/ScopeDiscoverInfoCache.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java](src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/AbstractStructuredStatement.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/AbstractStructuredStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredIter.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredIter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredAnonBreakTarget.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredAnonBreakTarget.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/placeholder/AbstractPlaceholder.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/placeholder/AbstractPlaceholder.java)
- [src/org/benf/cfr/reader/util/DecompilerComment.java](src/org/benf/cfr/reader/util/DecompilerComment.java)
- [src/org/benf/cfr/reader/util/DecompilerComments.java](src/org/benf/cfr/reader/util/DecompilerComments.java)
- [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java](src/org/benf/cfr/reader/util/getopt/OptionsImpl.java)

</details>



## Purpose and Scope

Op04 is the final stage of CFR's bytecode transformation pipeline, responsible for converting the linear list of SSA-form statements from Op03 into properly nested, hierarchical code structures suitable for Java source code generation. This stage creates the `Op04StructuredStatement` representations that directly correspond to Java's block-scoped syntax (loops, try-catch, if-else, etc.).

For information about the preceding SSA transformation stage, see [Op03: SSA Form and Control Flow](). For details on the output generation system that consumes Op04 structures, see [Output Generation]().

---

## Transformation Entry Point

The conversion from Op03 to Op04 occurs through `Op03SimpleStatement.createInitialStructuredBlock()`, which is called after all Op03 rewriting passes complete.

Title: Op03 to Op04 Initial Conversion
```mermaid
graph TB
    subgraph "Op03 Stage Output"
        Op03List["Op03SimpleStatement List<br/>Linear SSA statements"]
    end
    
    subgraph "Initial Op04 Conversion"
        CreatePlaceholders["getStructuredStatementPlaceHolder<br/>Create Op04 wrapper for each Op03"]
        RegisterMapping["GraphConversionHelper<br/>Map Op03 -> Op04"]
        PatchRelations["patchUpRelations<br/>Connect sources/targets"]
    end
    
    subgraph "Nesting Algorithm"
        BuildNested["buildNestedBlocks<br/>Core nesting algorithm"]
        BlockStack["Stack&lt;BlockIdentifier&gt;<br/>Track active scopes"]
        ProcessStatements["Sequential processing<br/>Enter/exit blocks"]
    end
    
    subgraph "Op04 Structure"
        Op04Root["Op04StructuredStatement<br/>Root with nested blocks"]
        BlockHierarchy["Block hierarchy<br/>Loops, try-catch, if-else"]
    end
    
    Op03List --> CreatePlaceholders
    CreatePlaceholders --> RegisterMapping
    RegisterMapping --> PatchRelations
    PatchRelations --> BuildNested
    BuildNested --> BlockStack
    BuildNested --> ProcessStatements
    ProcessStatements --> Op04Root
    Op04Root --> BlockHierarchy
```
Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:75-100](), [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:87-93]()

---

## Block Nesting Algorithm

The `buildNestedBlocks` method in `Op04StructuredStatement` implements the core algorithm for creating hierarchical block structures from a linear statement list. Each Op03 statement carries metadata about which blocks it belongs to via its `BlockIdentifier` set.

### Algorithm Overview

Title: Nesting Algorithm Data Flow
```mermaid
graph TB
    subgraph "Input"
        LinearStmts["Linear list of<br/>Op04StructuredStatement"]
        BlockMetadata["Each statement tagged with<br/>Set&lt;BlockIdentifier&gt;"]
    end
    
    subgraph "Processing State"
        CurrentBlock["currentBlock<br/>LinkedList of statements"]
        BlockStack["blocksCurrentlyIn<br/>Stack&lt;BlockIdentifier&gt;"]
        StackedBlocks["stackedBlocks<br/>Stack&lt;StackedBlock&gt;"]
    end
    
    subgraph "Block Lifecycle"
        CheckEnding["getEndingBlocks<br/>Compare wasIn vs nowIn"]
        ProcessEnding["processEndingBlocks<br/>Pop, wrap in Block"]
        CheckStarting["getStartingBlocks<br/>Detect new blocks"]
        ProcessStarting["Push to stack<br/>Create new currentBlock"]
    end
    
    subgraph "Block Construction"
        WrapBlock["new Block(statements, indenting)<br/>Wrap ended block"]
        ClaimBlock["claimBlock<br/>Parent claims child"]
        AddToOuter["Add to outer block<br/>if not claimed"]
    end
    
    LinearStmts --> CurrentBlock
    BlockMetadata --> CheckEnding
    BlockStack --> CheckEnding
    CheckEnding --> ProcessEnding
    ProcessEnding --> WrapBlock
    WrapBlock --> ClaimBlock
    ClaimBlock --> AddToOuter
    
    CheckStarting --> ProcessStarting
    ProcessStarting --> BlockStack
    ProcessStarting --> StackedBlocks
```

**Algorithm Steps:**

1. **Initialize** with an empty outer block and empty stack.
2. **For each statement sequentially:**
   - **Check ending blocks**: Compare the statement's `BlockIdentifier` set against the current stack to detect blocks that ended.
   - **Process endings**: Pop each ended block from stack, wrap its statements in a `Block` object, and let the parent statement "claim" it via `claimBlock`.
   - **Check starting blocks**: Detect if the statement starts a new block (set is larger than stack).
   - **Process starting**: Push new block onto stack, save current state, start new empty block.
   - **Add statement**: Add to current active block.
3. **Finalize**: Wrap any remaining unclosed blocks.

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java:47-84](), [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:30-56]()

### Block Claiming Mechanism

When a block ends, its containing statements are wrapped into a `Block` object. The algorithm then attempts to have the parent statement "claim" this block through the `claimBlock` method. This is how control flow structures become hierarchical.

| Statement Type | Claiming Behavior |
|----------------|-------------------|
| `StructuredIf` | Claims block as `ifTaken` (then branch) |
| `StructuredWhile` | Claims block as loop body |
| `StructuredSwitch` | Claims blocks as case bodies |
| `StructuredTry` | Claims block as try body |
| Default | Block added to outer container |

Sources: [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/AbstractStructuredStatement.java:58-60](), [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:63-80]()

---

## Structured Statement Hierarchy

Op04 uses a hierarchy of `StructuredStatement` implementations to represent different Java constructs. Each statement type knows how to dump itself to Java source code.

Title: StructuredStatement Entity Hierarchy
```mermaid
graph TB
    Interface["StructuredStatement<br/>(interface)"]
    Abstract["AbstractStructuredStatement<br/>Base implementation"]
    
    subgraph "Simple Statements"
        Assignment["StructuredAssignment<br/>var = expr"]
        Return["StructuredReturn<br/>return expr;"]
        Comment["StructuredComment<br/>// comment"]
    end
    
    subgraph "Block Statements"
        Block["Block<br/>{ statements }"]
        For["StructuredFor<br/>for (init;cond;upd) { }"]
        Iter["StructuredIter<br/>for (T x : col) { }"]
    end
    
    subgraph "Placeholders"
        Placeholder["AbstractPlaceholder<br/>Non-structural nodes"]
        BeginBlock["BeginBlock"]
        EndBlock["EndBlock"]
    end
    
    Interface --> Abstract
    Abstract --> Assignment
    Abstract --> Return
    Abstract --> Comment
    Abstract --> Block
    Abstract --> For
    Abstract --> Iter
    Interface --> Placeholder
    Placeholder --> BeginBlock
    Placeholder --> EndBlock
```

Each `StructuredStatement` implementation provides:
- `dump(Dumper)`: Output Java source code [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java:62-71]().
- `linearizeInto(List)`: Flatten into linear list for transformations [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java:92-95]().
- `traceLocalVariableScope(LValueScopeDiscoverer)`: Participate in variable scoping [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredIter.java:82-90]().
- `rewriteExpressions(ExpressionRewriter)`: Apply expression transformations [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java:143-147]().
- `transformStructuredChildren(StructuredStatementTransformer, StructuredScope)`: Apply tree transformations [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:31-33]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:21-80](), [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/AbstractStructuredStatement.java:23-51]()

---

## Op04 Transformer Pipeline

After the initial nested block structure is created, a series of transformers refine the code to produce idiomatic Java. These are orchestrated via `Op04StructuredStatement` static methods.

### Key Transformers and Rewriters

| Transformer | Purpose | Source |
|-------------|---------|--------|
| `UnusedAnonymousBlockFlattener` | Removes unnecessary `{}` blocks. | [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java:95-97]() |
| `SwitchExpressionRewriter` | Converts switch statements to switch expressions (J12+). | [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java:99-102]() |
| `ClashDeclarationReducer` | Reduces variable declarations in cases of liveness clashes. | [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java:104-107]() |
| `InstanceOfTreeTransformer` | Normalizes `instanceof` patterns for later stages. | [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java:110-114]() |
| `ObjectTypeUsageRewriter` | Detects where `var` was used in J10+. | [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java:91-93]() |

---

## Variable Scope Discovery

After the block structure is finalized, CFR must determine where to declare each local variable. This is handled by `LValueScopeDiscoverer`, which traverses the structured statement tree.

### Algorithm Overview

1. **Traversal**: The decompiler performs a recursive descent using `traceLocalVariableScope` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java:108-111]().
2. **Scope Tracking**: `scopeDiscoverer.enterBlock(this)` and `leaveBlock(this)` manage the active scope stack [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredIter.java:82-89]().
3. **Assignment Collection**: Assignments are tracked via `collectLValueAssignments` to identify where variables are first defined [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java:83-87]().
4. **Creator Marking**: The first assignment in the innermost common scope is marked as the "creator" via `markCreator` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java:90-103]().

### Special Case: Loop Variables

For loop variables (like `i` in `for(int i=0;...)`) are declared within the `StructuredFor` or `StructuredIter` header. The `isCreator` flag in these statements ensures the type is dumped in the header [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java:65-68]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LValueScopeDiscoverer.java](), [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java:139-146]()

---

## Recovery and Failure Handling

If the structuring process encounters impossible control flow (e.g., recursive inlining failures), it uses a `POISON` statement to indicate total analysis failure.

```java
private static final Op04StructuredStatement POISON = new Op04StructuredStatement(new StructuredComment("Analysis utterly failed (Recursive inlining?)"));
```

CFR also uses `DecompilerComment` objects to inject warnings into the code when structuring is incomplete or aggressive strategies were used, such as `UNABLE_TO_STRUCTURE` or `AGGRESSIVE_EXCEPTION_AGG`.

Sources: [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:87-89](), [src/org/benf/cfr/reader/util/DecompilerComment.java:10-13]()

---

# Page: Recovery and Error Handling

# Recovery and Error Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java](src/org/benf/cfr/reader/bytecode/CodeAnalyser.java)
- [src/org/benf/cfr/reader/bytecode/RecoveryOption.java](src/org/benf/cfr/reader/bytecode/RecoveryOption.java)
- [src/org/benf/cfr/reader/bytecode/RecoveryOptions.java](src/org/benf/cfr/reader/bytecode/RecoveryOptions.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/JoinBlocks.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/JoinBlocks.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SynchronizedRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SynchronizedRewriter.java)
- [src/org/benf/cfr/reader/entities/exceptions/BasicExceptions.java](src/org/benf/cfr/reader/entities/exceptions/BasicExceptions.java)
- [src/org/benf/cfr/reader/entities/exceptions/ExceptionCheck.java](src/org/benf/cfr/reader/entities/exceptions/ExceptionCheck.java)
- [src/org/benf/cfr/reader/entities/exceptions/ExceptionCheckImpl.java](src/org/benf/cfr/reader/entities/exceptions/ExceptionCheckImpl.java)
- [src/org/benf/cfr/reader/entities/exceptions/ExceptionCheckSimple.java](src/org/benf/cfr/reader/entities/exceptions/ExceptionCheckSimple.java)
- [src/org/benf/cfr/reader/util/DecompilerComment.java](src/org/benf/cfr/reader/util/DecompilerComment.java)
- [src/org/benf/cfr/reader/util/DecompilerComments.java](src/org/benf/cfr/reader/util/DecompilerComments.java)
- [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java](src/org/benf/cfr/reader/util/getopt/OptionsImpl.java)

</details>



This page documents CFR's sophisticated recovery system that enables successful decompilation of complex, obfuscated, or malformed bytecode. When the standard decompilation pipeline fails at any stage (Op02, Op03, or Op04), CFR attempts up to 10 progressively more aggressive recovery strategies, each modifying configuration options to work around the failure.

For information about the overall pipeline that this recovery system supports, see **4.1 Pipeline Overview**. For details on specific pipeline stages where failures can occur, see **4.3 Op02: Stack Analysis and Exception Handling**, **4.4 Op03: SSA Form and Control Flow**, and **4.5 Op04: Structured Code Generation**.

## Recovery System Architecture

The recovery system is implemented primarily in `CodeAnalyser` [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:81-81]() and consists of recovery strategy definitions, failure detection logic, and a commenting system that documents recovery measures.

**System Architecture and Code Entity Mapping**
```mermaid
graph TB
    subgraph "Natural Language: Entry & Metadata"
        GetAnalysis["CodeAnalyser.getAnalysis()"]
        BytecodeMeta["BytecodeMeta Class<br/>Scans for CodeInfoFlags"]
    end
    
    subgraph "Code Entity: Recovery Definitions"
        RecoveryOptions["RecoveryOptions Class"]
        RecoveryOption["RecoveryOption Abstract Class"]
        Strategies["recoveryOptionsArr[10]<br/>Progressive Strategy Array"]
    end
    
    subgraph "Code Entity: Recovery Types"
        TrooleanRO["RecoveryOption.TrooleanRO"]
        BooleanRO["RecoveryOption.BooleanRO"]
        IntRO["RecoveryOption.IntRO"]
    end
    
    subgraph "Natural Language: Pipeline Execution"
        Inner["CodeAnalyser.getAnalysisInner()"]
        Result["Op04StructuredStatement"]
        Poison["POISON Constant<br/>(Failure marker)"]
    end
    
    subgraph "Natural Language: Feedback"
        Comments["DecompilerComments Class"]
        Comment["DecompilerComment Class"]
    end
    
    GetAnalysis --> BytecodeMeta
    GetAnalysis --> Strategies
    Strategies --> RecoveryOptions
    RecoveryOptions --> RecoveryOption
    RecoveryOption --> TrooleanRO
    RecoveryOption --> BooleanRO
    RecoveryOption --> IntRO
    
    GetAnalysis --> Inner
    Inner --> Result
    Result -.-> Poison
    
    RecoveryOption -.adds.-> Comment
    Comment --> Comments
    Comments --> Result
```

**Recovery System Architecture**: This diagram bridges high-level recovery concepts to specific classes like `RecoveryOptions` [src/org/benf/cfr/reader/bytecode/RecoveryOptions.java:11-11]() and `RecoveryOption` [src/org/benf/cfr/reader/bytecode/RecoveryOption.java:11-11](). The `CodeAnalyser.getAnalysis()` method [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:181-241]() orchestrates the retry loop.

Sources: [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:81-241](), [src/org/benf/cfr/reader/bytecode/RecoveryOptions.java:11-46](), [src/org/benf/cfr/reader/bytecode/RecoveryOption.java:11-119]()

## Progressive Recovery Strategies

CFR defines 10 recovery strategies in the `recoveryOptionsArr` array [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:152-163](). Each strategy builds on previous ones by adding or modifying options via `RecoveryOptions` [src/org/benf/cfr/reader/bytecode/RecoveryOptions.java:18-23]().

### Strategy Table

| Pass | Name | Key Options Modified | Condition (BytecodeMeta) |
|------|------|---------------------|-----------|
| 0 | `recover0` | `RECOVER_TYPECLASHES`, `USE_RECOVERED_ITERATOR_TYPE_HINTS` | `LIVENESS_CLASH`, `ITERATED_TYPE_HINTS` |
| 1 | `recover0a` | + `FORCE_COND_PROPAGATE`, `FORCE_RETURNING_IFS` | Always valid |
| 2 | `recoverPre1` | + `FORCE_TOPSORT`, `REDUCE_COND_SCOPE`, `LENIENT=true`, `FORCE_PRUNE_EXCEPTIONS` | Always valid |
| 3 | `recover1` | + `FORCE_TOPSORT_NOPULL` | Always valid |
| 4 | `recover2` | + `FORCE_TOPSORT_EXTRA`, `FORCE_AGGRESSIVE_EXCEPTION_AGG2` | Always valid |
| 5 | `recoverExAgg` | `FORCE_AGGRESSIVE_EXCEPTION_AGG` | `USES_EXCEPTIONS` |
| 6 | `recover3` | + `COMMENT_MONITORS` | `USES_MONITORS` |
| 7 | `recover3a` | + `AGGRESSIVE_DO_COPY=4`, `AGGRESSIVE_DO_EXTENSION` | Always valid |
| 8 | `recoverIgnoreExceptions` | `IGNORE_EXCEPTIONS_ALWAYS=true` | User enabled `IGNORE_EXCEPTIONS` |
| 9 | `recoverMalformed2a` | + `ALLOW_MALFORMED_SWITCH` | `MALFORMED_SWITCH` detected |

Sources: [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:98-163](), [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java:391-467]()

### Recovery Option Application Logic

The `RecoveryOption.apply()` method [src/org/benf/cfr/reader/bytecode/RecoveryOption.java:32-32]() determines whether a strategy should be attempted. It uses `UnaryFunction<BytecodeMeta, Boolean> canhelp` [src/org/benf/cfr/reader/bytecode/RecoveryOption.java:13-13]() to check if the bytecode contains patterns that the option is designed to fix.

**Option Application Flow**
```mermaid
graph TD
    Start["RecoveryOptions.apply()"]
    Loop["For each RecoveryOption"]
    CheckMeta{"RecoveryOption.canhelp<br/>(BytecodeMeta)?"}
    Override{"mutableOptions.override()"}
    AddComment["appliedComments.add(decompilerComment)"]
    Result["RecoveryOptions.Applied object"]

    Start --> Loop
    Loop --> CheckMeta
    CheckMeta -- "True/Null" --> Override
    CheckMeta -- "False" --> Loop
    Override --> AddComment
    AddComment --> Loop
    Loop -- "Done" --> Result
```

**Recovery Strategy Selection**: This flowchart illustrates the logic in `RecoveryOptions.apply()` [src/org/benf/cfr/reader/bytecode/RecoveryOptions.java:37-45]() and `RecoveryOption.apply()` [src/org/benf/cfr/reader/bytecode/RecoveryOption.java:52-55]().

Sources: [src/org/benf/cfr/reader/bytecode/RecoveryOptions.java:37-45](), [src/org/benf/cfr/reader/bytecode/RecoveryOption.java:52-76]()

## Failure Detection and Result Comparison

The `CodeAnalyser.getAnalysis()` method [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:181-241]() manages the retry loop. If a pass fails, it compares the new result against the previous "best" failure.

### Poison and Failure States
- `POISON`: A static `Op04StructuredStatement` [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:88-88]() used to mark recursive inlining failures.
- `UNABLE_TO_STRUCTURE`: A `DecompilerComment` [src/org/benf/cfr/reader/util/DecompilerComment.java:10-10]() indicating Op04 stage failure.

### Comparison Logic
When comparing two failed results [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:209-221]():
1. If the new result did not throw an exception but the old one did, the new one is better.
2. If the old result had `UNABLE_TO_STRUCTURE` but the new one does not, the new one is better.
3. Otherwise, the old result is retained as the "best failure".

Sources: [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:209-221](), [src/org/benf/cfr/reader/util/DecompilerComment.java:10-10]()

## Decompiler Comments System

CFR uses `DecompilerComment` [src/org/benf/cfr/reader/util/DecompilerComment.java:8-8]() and `DecompilerComments` [src/org/benf/cfr/reader/util/DecompilerComments.java:10-10]() to provide feedback on the recovery process.

### Key Predefined Comments
| Constant | Message |
|----------|---------|
| `UNABLE_TO_STRUCTURE` | "Unable to fully structure code" [src/org/benf/cfr/reader/util/DecompilerComment.java:10-10]() |
| `AGGRESSIVE_EXCEPTION_AGG` | "Enabled aggressive exception aggregation" [src/org/benf/cfr/reader/util/DecompilerComment.java:12-12]() |
| `TYPE_CLASHES` | "Could not resolve type clashes" [src/org/benf/cfr/reader/util/DecompilerComment.java:22-22]() |
| `DROP_EXCEPTIONS` | "WARNING - dropped exception handling. Behaviour almost certainly changed." [src/org/benf/cfr/reader/util/DecompilerComment.java:18-18]() |
| `MALFORMED_SWITCH` | "Recovered potentially malformed switches." [src/org/benf/cfr/reader/util/DecompilerComment.java:44-44]() |

### Exception Checking
CFR performs detailed exception analysis via the `ExceptionCheck` interface [src/org/benf/cfr/reader/entities/exceptions/ExceptionCheck.java:9-9]().
- `ExceptionCheckImpl` [src/org/benf/cfr/reader/entities/exceptions/ExceptionCheckImpl.java:18-18]() tracks `caughtChecked` and `caughtUnchecked` exceptions to determine if code can be safely moved into try-blocks.
- `BasicExceptions` [src/org/benf/cfr/reader/entities/exceptions/BasicExceptions.java:13-13]() lists JVM-native exceptions like `NullPointerException` or `ArithmeticException` [src/org/benf/cfr/reader/entities/exceptions/BasicExceptions.java:14-27]().

Sources: [src/org/benf/cfr/reader/util/DecompilerComment.java:10-46](), [src/org/benf/cfr/reader/entities/exceptions/ExceptionCheckImpl.java:18-58](), [src/org/benf/cfr/reader/entities/exceptions/BasicExceptions.java:14-27]()

## Bytecode Metadata Scanning

Before attempting decompilation, `CodeAnalyser` uses `BytecodeMeta` (not provided in full, but referenced in [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:100-100]()) to scan raw instructions.

**Metadata to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Bytecode Patterns"
        Liveness["Liveness Clash"]
        Hints["Iterator Hints"]
        Monitors["Monitors"]
        Ex["Exceptions"]
    end
    
    subgraph "CodeAnalyser Definitions"
        recover0["recover0 strategy"]
        recover3["recover3 strategy"]
        recoverExAgg["recoverExAgg strategy"]
    end
    
    subgraph "OptionsImpl Configuration"
        RECOVER_TYPECLASHES["OptionsImpl.RECOVER_TYPECLASHES"]
        COMMENT_MONITORS["OptionsImpl.COMMENT_MONITORS"]
        FORCE_AGGRESSIVE_EXCEPTION_AGG["OptionsImpl.FORCE_AGGRESSIVE_EXCEPTION_AGG"]
    end
    
    Liveness -- "triggers" --> recover0
    recover0 -- "sets" --> RECOVER_TYPECLASHES
    
    Monitors -- "triggers" --> recover3
    recover3 -- "sets" --> COMMENT_MONITORS
    
    Ex -- "triggers" --> recoverExAgg
    recoverExAgg -- "sets" --> FORCE_AGGRESSIVE_EXCEPTION_AGG
```

**Metadata Mapping**: This diagram shows how specific bytecode patterns detected in `BytecodeMeta` trigger specific `RecoveryOptions` [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:99-109]() which in turn override flags in `OptionsImpl` [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java:391-467]().

Sources: [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:98-163](), [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java:391-467]()

---

# Page: Class File System

# Class File System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java](src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java](src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java)
- [src/org/benf/cfr/reader/entities/ClassFile.java](src/org/benf/cfr/reader/entities/ClassFile.java)
- [src/org/benf/cfr/reader/entities/Method.java](src/org/benf/cfr/reader/entities/Method.java)

</details>



## Purpose and Scope

The Class File System is responsible for parsing, representing, and analyzing individual Java class files. It provides the core data structures and operations for loading bytecode, extracting class metadata (fields, methods, signatures), managing inner classes, and coordinating the multi-pass analysis lifecycle. This system serves as the foundation upon which the bytecode transformation pipeline operates.

For information about the bytecode transformation stages themselves, see [Bytecode Analysis Pipeline](#4). For output generation from analyzed class files, see [Output Generation](#9).

---

## ClassFile: Core Data Structure

The `ClassFile` class [src/org/benf/cfr/reader/entities/ClassFile.java:91]() is the central entity representing a parsed Java class file. It encapsulates all class-level metadata and coordinates analysis across methods, fields, and inner classes.

### Construction and Parsing

```mermaid
graph TB
    ByteData["ByteData<br/>(raw class bytes)"]
    Constructor["ClassFile constructor<br/>[ClassFile.java:141]"]
    
    subgraph "Parsing Phase"
        Magic["Magic validation<br/>0xCAFEBABE"]
        Version["Class file version<br/>major/minor"]
        CP["ConstantPool<br/>[ClassFile.java:156]"]
        AccessFlags["Access flags<br/>[ClassFile.java:178]"]
        ThisClass["thisClass entry<br/>[ClassFile.java:174]"]
        Interfaces["Interface list<br/>[ClassFile.java:163-173]"]
        Fields["Field parsing<br/>[ClassFile.java:183-195]"]
        Methods["Method parsing<br/>[ClassFile.java:199-208]"]
        Attributes["Attribute parsing<br/>[ClassFile.java:227-233]"]
    end
    
    subgraph "Post-Construction"
        InnerClasses["loadInnerClasses()<br/>[ClassFile.java:864]"]
        DumperSelection["Dumper selection<br/>[ClassFile.java:264-287]"]
    end
    
    ByteData --> Constructor
    Constructor --> Magic
    Magic --> Version
    Version --> CP
    CP --> AccessFlags
    AccessFlags --> ThisClass
    ThisClass --> Interfaces
    Interfaces --> Fields
    Fields --> Methods
    Methods --> Attributes
    Attributes --> InnerClasses
    Attributes --> DumperSelection
```

**Key Components Parsed:**

| Offset | Component | Description |
|--------|-----------|-------------|
| 0 | Magic | Must be 0xCAFEBABE [src/org/benf/cfr/reader/entities/ClassFile.java:93]() |
| 4-7 | Version | Minor (4-5) and major (6-7) version [src/org/benf/cfr/reader/entities/ClassFile.java:94-95]() |
| 8+ | Constant Pool | Variable-length constant pool [src/org/benf/cfr/reader/entities/ClassFile.java:97]() |
| Variable | Access Flags | Class modifiers (public, final, abstract, etc.) [src/org/benf/cfr/reader/entities/ClassFile.java:178]() |
| Variable | This/Super/Interfaces | Class hierarchy information [src/org/benf/cfr/reader/entities/ClassFile.java:163-174]() |
| Variable | Fields | Field definitions [src/org/benf/cfr/reader/entities/ClassFile.java:183-195]() |
| Variable | Methods | Method definitions [src/org/benf/cfr/reader/entities/ClassFile.java:199-208]() |
| Variable | Attributes | Class-level attributes [src/org/benf/cfr/reader/entities/ClassFile.java:227-233]() |

**Sources:** [src/org/benf/cfr/reader/entities/ClassFile.java:93-233](), [src/org/benf/cfr/reader/entities/ClassFile.java:141-353]()

---

### Multi-Pass Analysis Lifecycle

The `ClassFile` undergoes multiple analysis passes to progressively refine its understanding:

```mermaid
graph TB
    Construction["Construction Phase<br/>loadInnerClasses()"]
    
    subgraph "Analysis Pass 1 (Inner First)"
        InnerFirst["analyseInnerClassesPass1<br/>[ClassFile.java:919]"]
        P1Methods["Method analysis<br/>analyse()"]
        P1Whole["wholeClassAnalysisPass1<br/>[CodeAnalyserWholeClass.java:39]"]
    end
    
    subgraph "Analysis Pass 2 (Outer First)"
        P2Outer["analysePassOuterFirst<br/>[ClassFile.java:927]"]
        P2Whole["wholeClassAnalysisPass2<br/>[CodeAnalyserWholeClass.java:533]"]
        P2Synthetic["Synthetic removal<br/>Inner class fixes"]
    end
    
    subgraph "Analysis Pass 3 (After Type Usage)"
        TypeCollection["Type usage collection<br/>dump(typeUsageCollectingDumper)"]
        P3Whole["wholeClassAnalysisPass3<br/>[CodeAnalyserWholeClass.java:505]"]
        P3Dead["Dead method removal<br/>Boilerplate removal"]
    end
    
    Construction --> InnerFirst
    InnerFirst --> P1Methods
    P1Methods --> P1Whole
    P1Whole --> P2Outer
    P2Outer --> P2Whole
    P2Whole --> P2Synthetic
    P2Synthetic --> TypeCollection
    TypeCollection --> P3Whole
    P3Whole --> P3Dead
```

**Pass 1 - Inner Class First** [src/org/benf/cfr/reader/entities/ClassFile.java:919-924]():
- Analyses inner classes before outer classes.
- Performs enum rewriting [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:46](), generic cleanup, and assert resugaring.

**Pass 2 - Outer Class First** [src/org/benf/cfr/reader/entities/ClassFile.java:927-939]():
- Processes outer classes before inner.
- Fixes inner class constructor synthetic arguments [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:161-168]().
- Inlines synthetic accessors [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:127-134]().

**Pass 3 - Final Cleanup** [src/org/benf/cfr/reader/entities/ClassFile.java:941-959]():
- Removes redundant super calls [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:109-116]().
- Removes dead/boilerplate methods [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:72-74]().

For details, see [ClassFile Structure](#5.1).

**Sources:** [src/org/benf/cfr/reader/entities/ClassFile.java:919-959](), [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:35-168]()

---

## Methods and Method Prototypes

### Method Representation

The `Method` class [src/org/benf/cfr/reader/entities/Method.java:45]() represents a method within a class file. It manages the `AttributeCode` [src/org/benf/cfr/reader/entities/Method.java:94]() and coordinates the analysis of the method body.

**Method Constructor Types** [src/org/benf/cfr/reader/entities/Method.java:47-71]():

| Type | Description |
|------|-------------|
| `STATIC_CONSTRUCTOR` | Static initializer `<clinit>` |
| `CONSTRUCTOR` | Instance initializer `<init>` |
| `ENUM_CONSTRUCTOR` | Synthetic-arg enum constructor |
| `ECLIPSE_ENUM_CONSTRUCTOR` | Eclipse-specific enum constructor |

### MethodPrototype: Signature Representation

The `MethodPrototype` class [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java:36]() represents the complete signature, handling generic types and synthetic parameters.

**Enum Constructor Special Handling** [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java:104-125]():
- Enum constructors get synthetic `String` and `int` args prepended if not synthetic.
- These args are hidden from display [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java:120-121]() during normal decompilation.

For details, see [Methods and Prototypes](#5.2).

**Sources:** [src/org/benf/cfr/reader/entities/Method.java:45-139](), [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java:36-146]()

---

## Fields and Name Resolution

Fields are represented by `ClassFileField` [src/org/benf/cfr/reader/entities/ClassFile.java:103](). CFR must resolve potential name collisions, especially in obfuscated code where fields might share names but have different types.

```mermaid
graph TB
    Calculate["calculateFieldsByName()<br/>[ClassFile.java:572]"]
    
    subgraph "Name Indexing"
        ByName["Map&lt;String, Map&lt;JavaTypeInstance, ClassFileField&gt;&gt;<br/>fieldsByName"]
        Check["Check for duplicates"]
    end
    
    subgraph "Disambiguation Strategies"
        RenameSmall["Rename small members<br/>RENAME_SMALL_MEMBERS option"]
        RenameDup["Rename duplicates<br/>RENAME_DUP_MEMBERS option"]
    end
    
    Calculate --> ByName
    ByName --> Check
    Check --> RenameSmall
    Check --> RenameDup
```

For details, see [Fields and Name Resolution](#5.3).

**Sources:** [src/org/benf/cfr/reader/entities/ClassFile.java:103-104](), [src/org/benf/cfr/reader/entities/ClassFile.java:572-620]()

---

## Inner Classes

### Inner Class Detection and Loading

Inner classes are detected from the `InnerClasses` attribute and loaded recursively [src/org/benf/cfr/reader/entities/ClassFile.java:864-907]().

**Static Inference for Anonymous Classes** [src/org/benf/cfr/reader/entities/ClassFile.java:806-849]():
CFR infers staticness for anonymous classes (often lost in later JDK versions) by checking the enclosing method's static flag [src/org/benf/cfr/reader/entities/ClassFile.java:827]().

### Synthetic Member Handling

Inner classes generate synthetic members, such as `this$0` fields, which are identified and hidden during the analysis passes in `CodeAnalyserWholeClass` [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:77-79]().

For details, see [Inner Classes](#5.4).

**Sources:** [src/org/benf/cfr/reader/entities/ClassFile.java:806-907](), [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:76-82]()

---

# Page: ClassFile Structure

# ClassFile Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java](src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java](src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java)
- [src/org/benf/cfr/reader/entities/ClassFile.java](src/org/benf/cfr/reader/entities/ClassFile.java)
- [src/org/benf/cfr/reader/entities/Method.java](src/org/benf/cfr/reader/entities/Method.java)
- [src/org/benf/cfr/reader/entities/attributes/Attribute.java](src/org/benf/cfr/reader/entities/attributes/Attribute.java)
- [src/org/benf/cfr/reader/entities/attributes/AttributeAnnotationDefault.java](src/org/benf/cfr/reader/entities/attributes/AttributeAnnotationDefault.java)
- [src/org/benf/cfr/reader/entities/attributes/AttributeBootstrapMethods.java](src/org/benf/cfr/reader/entities/attributes/AttributeBootstrapMethods.java)
- [src/org/benf/cfr/reader/entities/attributes/AttributeCode.java](src/org/benf/cfr/reader/entities/attributes/AttributeCode.java)
- [src/org/benf/cfr/reader/entities/attributes/AttributeConstantValue.java](src/org/benf/cfr/reader/entities/attributes/AttributeConstantValue.java)
- [src/org/benf/cfr/reader/entities/attributes/AttributeDeprecated.java](src/org/benf/cfr/reader/entities/attributes/AttributeDeprecated.java)
- [src/org/benf/cfr/reader/entities/attributes/AttributeExceptions.java](src/org/benf/cfr/reader/entities/attributes/AttributeExceptions.java)
- [src/org/benf/cfr/reader/entities/attributes/AttributeLineNumberTable.java](src/org/benf/cfr/reader/entities/attributes/AttributeLineNumberTable.java)
- [src/org/benf/cfr/reader/entities/attributes/AttributeLocalVariableTable.java](src/org/benf/cfr/reader/entities/attributes/AttributeLocalVariableTable.java)
- [src/org/benf/cfr/reader/entities/attributes/AttributeParameterAnnotations.java](src/org/benf/cfr/reader/entities/attributes/AttributeParameterAnnotations.java)
- [src/org/benf/cfr/reader/entities/attributes/AttributeSignature.java](src/org/benf/cfr/reader/entities/attributes/AttributeSignature.java)
- [src/org/benf/cfr/reader/entities/attributes/AttributeUnknown.java](src/org/benf/cfr/reader/entities/attributes/AttributeUnknown.java)

</details>



**Purpose**: This page documents the `ClassFile` entity, which represents a parsed Java class file in CFR. It covers the construction process, internal structure, storage of class members, and the multi-pass analysis lifecycle. `ClassFile` is the central data structure that holds all information about a class during decompilation.

**Scope**: This page focuses on the structure and lifecycle of `ClassFile` objects. For information about method-specific analysis, see [Methods and Prototypes](#5.2). For field handling details, see [Fields and Name Resolution](#5.3). For inner class processing, see [Inner Classes](#5.4).

---

## Overview

The `ClassFile` class [src/org/benf/cfr/reader/entities/ClassFile.java:91-91]() is the primary entity representing a Java class file in CFR. It implements both `Dumpable` and `TypeUsageCollectable` interfaces, making it capable of being output as Java source code and tracking type dependencies.

A `ClassFile` is constructed directly from raw bytecode (`ByteData`) and parses the standard JVM class file format, extracting all necessary information for decompilation. It serves as a container for:
- The constant pool
- Access flags
- Field and method definitions
- Class attributes
- Inner class relationships
- Generic type information

Title: ClassFile Internal Composition
```mermaid
graph TB
    ByteData["ByteData<br/>(Raw Bytecode)"]
    Constructor["ClassFile Constructor<br/>[Line 141-353]"]
    
    ConstantPool["ConstantPool<br/>Entries & References"]
    AccessFlags["Set&lt;AccessFlag&gt;<br/>Class Modifiers"]
    Fields["List&lt;ClassFileField&gt;<br/>Field Definitions"]
    Methods["List&lt;Method&gt;<br/>Method Definitions"]
    Attributes["AttributeMap<br/>Class Attributes"]
    InnerClasses["Map&lt;JavaTypeInstance, Pair&gt;<br/>Inner Class Info"]
    ClassSignature["ClassSignature<br/>Generic Type Info"]
    
    DCCommonState["DCCommonState<br/>Global Analysis State"]
    
    ByteData --> Constructor
    DCCommonState --> Constructor
    
    Constructor --> ConstantPool
    Constructor --> AccessFlags
    Constructor --> Fields
    Constructor --> Methods
    Constructor --> Attributes
    Constructor --> InnerClasses
    Constructor --> ClassSignature
    
    ConstantPool -.references.-> DCCommonState
    Fields -.uses.-> ConstantPool
    Methods -.uses.-> ConstantPool
    Attributes -.uses.-> ConstantPool
```

**Sources**: [src/org/benf/cfr/reader/entities/ClassFile.java:91-353]()

---

## Construction and Bytecode Parsing

### Magic Number and Version Validation

The `ClassFile` constructor begins by validating the class file format and extracting version information:

Title: ClassFile Header Validation
```mermaid
graph LR
    subgraph "Bytecode Offsets"
        Magic["OFFSET_OF_MAGIC<br/>0xCAFEBABE"]
        Minor["OFFSET_OF_MINOR"]
        Major["OFFSET_OF_MAJOR"]
        CPCount["OFFSET_OF_CONSTANT_POOL_COUNT"]
    end
    
    Magic --> Validate{Valid Magic?}
    Validate -->|No| Error["ConfusedCFRException"]
    Validate -->|Yes| ReadVersion["Read Version Info"]
    
    Minor --> ReadVersion
    Major --> ReadVersion
    
    ReadVersion --> CreateCFV["Create ClassFileVersion"]
    CreateCFV --> ForcedCheck{Forced Version?}
    ForcedCheck -->|Yes| UseForced["Use Forced Version"]
    ForcedCheck -->|No| UseActual["Use Actual Version"]
```

The magic number validation occurs at [src/org/benf/cfr/reader/entities/ClassFile.java:145-146]():
```java
int magic = data.getS4At(OFFSET_OF_MAGIC);
if (magic != 0xCAFEBABE) throw new ConfusedCFRException(...)
```

Version forcing is supported via the `FORCE_CLASSFILEVER` option, allowing override of the bytecode-declared version [src/org/benf/cfr/reader/entities/ClassFile.java:151-153]().

**Sources**: [src/org/benf/cfr/reader/entities/ClassFile.java:93-96](), [src/org/benf/cfr/reader/entities/ClassFile.java:141-153]()

### Sequential Parsing Structure

Class file parsing follows the JVM specification structure with fixed and variable offsets:

| Offset Constant | Byte Position | Content | Size |
|-----------------|---------------|---------|------|
| `OFFSET_OF_MAGIC` | 0 | Magic number | 4 bytes |
| `OFFSET_OF_MINOR` | 4 | Minor version | 2 bytes |
| `OFFSET_OF_MAJOR` | 6 | Major version | 2 bytes |
| `OFFSET_OF_CONSTANT_POOL_COUNT` | 8 | CP count | 2 bytes |
| `OFFSET_OF_CONSTANT_POOL` | 10 | CP entries | Variable |
| (computed) | Variable | Access flags | 2 bytes |
| (computed) | Variable | This class | 2 bytes |
| (computed) | Variable | Super class | 2 bytes |
| (computed) | Variable | Interfaces | Variable |
| (computed) | Variable | Fields | Variable |
| (computed) | Variable | Methods | Variable |
| (computed) | Variable | Attributes | Variable |

After the constant pool is parsed, all subsequent offsets are computed dynamically based on the variable-length sections [src/org/benf/cfr/reader/entities/ClassFile.java:157-226]().

**Sources**: [src/org/benf/cfr/reader/entities/ClassFile.java:93-99](), [src/org/benf/cfr/reader/entities/ClassFile.java:155-226]()

---

## Core Components

### Constant Pool

The `ConstantPool` is constructed immediately after version validation and serves as the foundation for all other parsing operations:

Title: Constant Pool Initialization
```mermaid
graph TB
    ByteData["ByteData at OFFSET_OF_CONSTANT_POOL"]
    CPCount["Constant Pool Count"]
    
    ByteData --> ConstantPool["ConstantPool Constructor"]
    CPCount --> ConstantPool
    ClassFile["ClassFile Reference"] --> ConstantPool
    DCCommonState["DCCommonState"] --> ConstantPool
    
    ConstantPool --> CPEntries["ConstantPoolEntry Objects"]
    ConstantPool --> RawLength["getRawByteLength()"]
    
    CPEntries --> ThisClass["thisClass<br/>ConstantPoolEntryClass"]
    CPEntries --> SuperClass["rawSuperClass<br/>ConstantPoolEntryClass"]
    CPEntries --> Interfaces["rawInterfaces<br/>List&lt;ConstantPoolEntryClass&gt;"]
```

The constant pool is created at [src/org/benf/cfr/reader/entities/ClassFile.java:156-156]() and provides centralized access to all constant pool entries. It maintains references to `DCCommonState` for global context and is used by all fields, methods, and attributes during parsing.

**Sources**: [src/org/benf/cfr/reader/entities/ClassFile.java:101-101](), [src/org/benf/cfr/reader/entities/ClassFile.java:156-156]()

### Access Flags and Class Identity

Access flags are read immediately after the constant pool and enhanced with attribute-derived flags:

Title: Access Flag Processing
```mermaid
graph LR
    RawFlags["Raw Access Flags"]
    AccessFlagBuild["AccessFlag.build()"]
    
    RawFlags --> AccessFlagBuild
    AccessFlagBuild --> FlagSet["Set&lt;AccessFlag&gt;"]
    
    Attributes["AttributeMap"] --> ApplyAttrs["AccessFlag.applyAttributes()"]
    FlagSet --> ApplyAttrs
    ApplyAttrs --> Enhanced["Enhanced Flags<br/>+ Synthetic, etc."]
    
    PermittedSubclasses{Has<br/>PermittedSubclasses?} --> CheckSealed{Sealed<br/>Option?}
    CheckSealed -->|Yes| AddSealed["Add ACC_FAKE_SEALED"]
    CheckSealed -->|No| AddComment["Add CHECK_SEALED comment"]
```

The class identity information extracted includes:
- `thisClass`: A `ConstantPoolEntryClass` representing this class [src/org/benf/cfr/reader/entities/ClassFile.java:174-174]()
- `rawSuperClass`: The super class entry, or `null` for `java.lang.Object` [src/org/benf/cfr/reader/entities/ClassFile.java:244-248]()
- `rawInterfaces`: List of implemented interfaces [src/org/benf/cfr/reader/entities/ClassFile.java:163-176]()

Sealed class handling is particularly interesting - if the class has `PermittedSubclasses` attribute, CFR adds a fake `ACC_FAKE_SEALED` flag if the option is enabled, or adds a decompiler comment otherwise [src/org/benf/cfr/reader/entities/ClassFile.java:235-241]().

**Sources**: [src/org/benf/cfr/reader/entities/ClassFile.java:102-102](), [src/org/benf/cfr/reader/entities/ClassFile.java:178-178](), [src/org/benf/cfr/reader/entities/ClassFile.java:234-241](), [src/org/benf/cfr/reader/entities/ClassFile.java:244-250]()

### Fields Storage and Indexing

Fields are parsed from bytecode and wrapped in `ClassFileField` objects with literal rewriting support:

Title: Field Parsing and Indexing
```mermaid
graph TB
    FieldData["ByteData at Fields Offset"]
    NumFields["Field Count"]
    
    FieldData --> Factory["ContiguousEntityFactory.build()"]
    NumFields --> Factory
    
    Factory --> TempFields["List&lt;Field&gt;"]
    TempFields --> Rewriter["LiteralRewriter"]
    Rewriter --> ClassFileFields["List&lt;ClassFileField&gt;"]
    
    ClassFileFields --> LazyIndex{fieldsByName<br/>accessed?}
    LazyIndex -->|Yes| Calculate["calculateFieldsByName()"]
    Calculate --> ByName["Map&lt;String, Map&lt;JavaTypeInstance, ClassFileField&gt;&gt;"]
    
    ByName --> Methods["getFieldByName()<br/>hasLocalField()"]
```

Field indexing is **lazy** - the `fieldsByName` map is not constructed during initial parsing, but only when first accessed via `ensureFieldsByName()` [src/org/benf/cfr/reader/entities/ClassFile.java:522-526](). This optimization avoids unnecessary work for classes where field lookup is not needed.

The indexing process [src/org/benf/cfr/reader/entities/ClassFile.java:572-620]() performs several important tasks:
1. Checks for illegal identifiers and adds warnings
2. Applies `RENAME_SMALL_MEMBERS` threshold
3. Detects field name collisions (same name, different types)
4. Marks fields for disambiguation if `RENAME_DUP_MEMBERS` is enabled

**Sources**: [src/org/benf/cfr/reader/entities/ClassFile.java:103-104](), [src/org/benf/cfr/reader/entities/ClassFile.java:183-195](), [src/org/benf/cfr/reader/entities/ClassFile.java:522-620]()

### Methods Storage and Lookup

Methods are parsed and stored with multiple access patterns:

Title: Method Collection and Lookup
```mermaid
graph TB
    MethodData["ByteData at Methods Offset"]
    NumMethods["Method Count"]
    CPRef["ConstantPool"]
    CFV["ClassFileVersion"]
    
    MethodData --> Build["ContiguousEntityFactory.build()"]
    NumMethods --> Build
    CPRef --> Build
    CFV --> Build
    ClassFileThis["ClassFile.this"] --> Build
    DCCommonState --> Build
    
    Build --> MethodList["List&lt;Method&gt;"]
    
    MethodList --> AccessPatterns["Access Patterns"]
    
    AccessPatterns --> ByName["methodsByName<br/>Map&lt;String, List&lt;Method&gt;&gt;"]
    AccessPatterns --> ByPrototype["getMethodByPrototypeOrNull()"]
    AccessPatterns --> ByNameSingle["getSingleMethodByNameOrNull()"]
    AccessPatterns --> Constructors["getConstructors()"]
    AccessPatterns --> OverloadSet["getOverloadMethodSet()"]
```

The `methodsByName` map is also **lazily populated** when first accessed [src/org/benf/cfr/reader/entities/ClassFile.java:769-780]().

Method lookup supports several use cases:
- **By prototype**: Exact matching or generic matching with `equalsMatch` and `equalsGeneric` [src/org/benf/cfr/reader/entities/ClassFile.java:725-742]()
- **By name**: All methods with a given name [src/org/benf/cfr/reader/entities/ClassFile.java:783-787]()
- **Constructors only**: Filtered by `isConstructor()` [src/org/benf/cfr/reader/entities/ClassFile.java:790-796]()
- **Overload sets**: All methods that could be candidates for overload resolution [src/org/benf/cfr/reader/entities/ClassFile.java:657-717]()

**Sources**: [src/org/benf/cfr/reader/entities/ClassFile.java:106-108](), [src/org/benf/cfr/reader/entities/ClassFile.java:197-223](), [src/org/benf/cfr/reader/entities/ClassFile.java:725-796]()

### Attribute Processing

Attributes are parsed into an `AttributeMap` that provides type-safe access by attribute name:

Title: Attribute Map Population
```mermaid
graph LR
    AttrData["ByteData at Attributes Offset"]
    AttrCount["Attribute Count"]
    
    AttrData --> Factory["ContiguousEntityFactory.build()"]
    AttrCount --> Factory
    AttrFactory["AttributeFactory.getBuilder()"] --> Factory
    
    Factory --> AttrList["List&lt;Attribute&gt;"]
    AttrList --> AttrMap["AttributeMap"]
    
    AttrMap --> KnownAttrs["Known Attributes"]
    
    KnownAttrs --> InnerClasses["AttributeInnerClasses"]
    KnownAttrs --> Signature["AttributeSignature"]
    KnownAttrs --> Module["AttributeModule"]
    KnownAttrs --> EnclosingMethod["AttributeEnclosingMethod"]
    KnownAttrs --> Bootstrap["AttributeBootstrapMethods"]
    KnownAttrs --> Annotations["Annotation Attributes"]
    KnownAttrs --> PermittedSubs["AttributePermittedSubclasses"]
```

The `AttributeMap` provides type-safe retrieval via `getByName()` using typed constants like `AttributeInnerClasses.ATTRIBUTE_NAME` [src/org/benf/cfr/reader/entities/ClassFile.java:233-233]().

**Sources**: [src/org/benf/cfr/reader/entities/ClassFile.java:112-112](), [src/org/benf/cfr/reader/entities/ClassFile.java:224-233]()

---

## Type Information and Signatures

### ClassSignature Construction

The `ClassSignature` encapsulates generic type information for the class:

Title: Generic Signature Parsing
```mermaid
graph TB
    SigAttr["AttributeSignature"]
    RawSuper["rawSuperClass"]
    RawInterfaces["rawInterfaces"]
    CP["ConstantPool"]
    
    SigAttr --> GetSig["getSignature()"]
    RawSuper --> GetSig
    RawInterfaces --> GetSig
    CP --> GetSig
    
    GetSig --> ClassSig["ClassSignature"]
    
    ClassSig --> Components["Components"]
    
    Components --> FormalTypeParams["List&lt;FormalTypeParameter&gt;"]
    Components --> SuperClass["JavaTypeInstance<br/>(Superclass with generics)"]
    Components --> Interfaces["List&lt;JavaTypeInstance&gt;<br/>(Interfaces with generics)"]
```

The signature is obtained via the `getSignature()` helper method [src/org/benf/cfr/reader/entities/ClassFile.java:250-250](), which:
1. Checks for `AttributeSignature` on the class
2. If present, parses generic signature
3. If absent, constructs simple signature from raw super/interfaces

**Signature validation**: If the class file version is before Java 6 but contains generic signatures, CFR upgrades the assumed version to Java 6 and adds a comment [src/org/benf/cfr/reader/entities/ClassFile.java:292-307]().

**Sources**: [src/org/benf/cfr/reader/entities/ClassFile.java:118-118](), [src/org/benf/cfr/reader/entities/ClassFile.java:250-250](), [src/org/benf/cfr/reader/entities/ClassFile.java:292-311]()

### BindingSuperContainer

The `BindingSuperContainer` is constructed lazily to provide efficient access to superclass hierarchy with generic bindings:

Title: Hierarchy Binding Resolution
```mermaid
graph TB
    ClassSig["ClassSignature"]
    ThisType["getClassType()"]
    CP["ConstantPool"]
    
    ClassSig --> GetBindingSupers["getBindingSupers()"]
    ThisType --> GetBindingSupers
    CP --> GetBindingSupers
    
    GetBindingSupers --> BSC["BindingSuperContainer"]
    
    BSC --> Operations["Operations"]
    
    Operations --> GetBoundSuper["getBoundSuperForBase()"]
    Operations --> ContainsBase["containsBase()"]
    Operations --> GetBoundSuperClasses["getBoundSuperClasses()"]
```

This container is used extensively during method resolution to determine the correct generic bindings when calling methods on superclass references [src/org/benf/cfr/reader/entities/ClassFile.java:977-999]().

**Sources**: [src/org/benf/cfr/reader/entities/ClassFile.java:132-132](), [src/org/benf/cfr/reader/entities/ClassFile.java:976-1021]()

---

## Inner Class Management

### Loading Inner Classes

Inner classes are discovered and loaded during the `loadInnerClasses()` phase, which must be called immediately after construction:

Title: Inner Class Loading Workflow
```mermaid
graph TB
    Constructor["ClassFile Constructor Complete"]
    
    Constructor --> LoadInner["loadInnerClasses()"]
    
    LoadInner --> GetAttr["Get AttributeInnerClasses"]
    
    GetAttr --> InfoList["List&lt;InnerClassAttributeInfo&gt;"]
    
    InfoList --> Iterate["Iterate Each Entry"]
    
    Iterate --> CheckThis{Is this class itself?}
    CheckThis -->|Yes| UpdateFlags["Update accessFlags"]
    CheckThis -->|No| CheckInner{Is inner of this class?}
    
    CheckInner -->|Yes| LoadClass["Load Inner ClassFile"]
    LoadClass --> Recursive["Recursively load inners"]
    Recursive --> Store["Store in innerClassesByTypeInfo"]
    
    CheckInner -->|No| Skip["Skip (not direct inner)"]
```

Key aspects of inner class loading:
1. **Self-discovery**: The class may discover its own inner class status [src/org/benf/cfr/reader/entities/ClassFile.java:874-886]()
2. **Static inference**: For anonymous classes in Java 8+, CFR infers static-ness from the enclosing method [src/org/benf/cfr/reader/entities/ClassFile.java:879-883]()
3. **Recursive loading**: Inner classes are loaded recursively to build the full hierarchy [src/org/benf/cfr/reader/entities/ClassFile.java:896-906]()

**Sources**: [src/org/benf/cfr/reader/entities/ClassFile.java:110-110](), [src/org/benf/cfr/reader/entities/ClassFile.java:806-917]()

### Anonymous Class Static Inference

A particularly complex piece of logic handles the Java 8+ bug where anonymous classes lose their static marker:

Title: Static Inference for Anonymous Inners
```mermaid
graph TB
    AnonymousClass["Anonymous Inner Class (Java 8+)"]
    
    AnonymousClass --> HasEncloser{Has EnclosingMethod?}
    
    HasEncloser -->|Yes| GetEncloser["Get AttributeEnclosingMethod"]
    HasEncloser -->|No| NotStatic["Cannot Infer"]
    
    GetEncloser --> ParseProto["Parse Method Prototype"]
    
    ParseProto --> FindMethod{Find method in outer?}
    
    FindMethod -->|Yes| CheckStatic{Is enclosing method static?}
    
    CheckStatic -->|Yes| MarkStatic["Mark Inner Class as Static"]
    CheckStatic -->|No| NotStatic3["Leave as Instance"]
```

This handles the Java bug [JDK-8034044](https://bugs.java.com/bugdatabase/view_bug.do?bug_id=8034044) where the static marker was removed from anonymous classes [src/org/benf/cfr/reader/entities/ClassFile.java:806-849]().

**Sources**: [src/org/benf/cfr/reader/entities/ClassFile.java:806-849](), [src/org/benf/cfr/reader/entities/ClassFile.java:876-883]()

---

## Dumper Selection Strategy

Based on the class's characteristics, different `ClassFileDumper` implementations are selected:

Title: Output Dumper Selection Logic
```mermaid
graph TB
    ClassFile["ClassFile Instance"]
    
    ClassFile --> CheckInterface{ACC_INTERFACE?}
    
    CheckInterface -->|Yes| CheckAnnotation{ACC_ANNOTATION?}
    CheckAnnotation -->|Yes| AnnotationDumper["ClassFileDumperAnnotation"]
    CheckAnnotation -->|No| InterfaceDumper["ClassFileDumperInterface"]
    
    CheckInterface -->|No| CheckModule{ACC_MODULE?}
    
    CheckModule -->|Yes| ModuleDumper["ClassFileDumperModule"]
    
    CheckModule -->|No| NormalDumper["ClassFileDumperNormal"]
    
    subgraph "Specialized Overrides"
        EnumDumper["ClassFileDumperEnum"]
        RecordDumper["ClassFileDumperRecord"]
        AnonDumper["ClassFileDumperAnonymousInner"]
    end
```

The initial dumper is selected in the constructor [src/org/benf/cfr/reader/entities/ClassFile.java:257-287](). However, this can be overridden later:
- **Enum classes**: `EnumClassRewriter` sets `ClassFileDumperEnum` [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:46-46]()
- **Record classes**: `RecordRewriter` sets `ClassFileDumperRecord` [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:98-98]()

**Sources**: [src/org/benf/cfr/reader/entities/ClassFile.java:134-134](), [src/org/benf/cfr/reader/entities/ClassFile.java:257-287](), [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:46-46](), [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:98-98]()

---

## Multi-Pass Analysis Lifecycle

The `ClassFile` undergoes multiple analysis passes, each building on the previous:

Title: Analysis Pass Pipeline
```mermaid
graph TB
    Construction["ClassFile Construction"]
    
    Construction --> LoadInner["loadInnerClasses()"]
    
    LoadInner --> AnalyseMid["analyseMid() (Inner-First)"]
    
    AnalyseMid --> WholeClass1["wholeClassAnalysisPass1"]
    
    WholeClass1 --> Pass1Tasks["Enum Rewriting<br/>Assert Resugaring<br/>Constructor Tidying<br/>Static Lifting"]
    
    Pass1Tasks --> AnalyseTop["analyseTop()"]
    
    AnalyseTop --> PassOuterFirst2["wholeClassAnalysisPass2"]
    
    PassOuterFirst2 --> Pass2Tasks["Fix Inner Constructor Args<br/>Inline Accessors<br/>Rename Hiding Variables"]
    
    Pass2Tasks --> CollectTypes["collectTypeUsages()"]
    
    CollectTypes --> PassOuterFirst3["wholeClassAnalysisPass3"]
    
    PassOuterFirst3 --> Pass3Tasks["Remove Redundant Supers<br/>Remove Dead Methods"]
```

### Phase 1: analyseMid (Inner Classes First)

The `analyseMid()` method [src/org/benf/cfr/reader/entities/ClassFile.java:1024-1060]() ensures that inner classes are fully analyzed before the outer class. Key steps:

1. **Prevent re-analysis**: Checks `begunAnalysis` flag [src/org/benf/cfr/reader/entities/ClassFile.java:1026-1029]()
2. **Inner classes first**: Recursively calls `analyseMid()` on all inner classes [src/org/benf/cfr/reader/entities/ClassFile.java:1034-1036]()
3. **Synthetic methods first**: Analyzes synthetic methods to tag them appropriately [src/org/benf/cfr/reader/entities/ClassFile.java:1042-1053]()
4. **Regular methods**: Analyzes all other methods [src/org/benf/cfr/reader/entities/ClassFile.java:1054-1060]()

**Sources**: [src/org/benf/cfr/reader/entities/ClassFile.java:1024-1060]()

### Phase 2: Whole Class Analysis Pass 1

Executed via `wholeClassAnalysisPass1()` in `CodeAnalyserWholeClass` [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:39-95](), this pass performs class-wide transformations:

| Transformation | Condition | Purpose |
|---------------|-----------|---------|
| `EnumClassRewriter.rewriteEnumClass()` | Always | Extract enum entries, hide synthetic methods |
| `removeIllegalGenerics()` | `REMOVE_BAD_GENERICS` | Remove generic parameters that shouldn't be in method bodies |
| `resugarAsserts()` | `SUGAR_ASSERTS` | Convert `$assertionsDisabled` checks back to `assert` |
| `tidyAnonymousConstructors()` | Always | Clean up anonymous class constructor calls |
| `liftStaticInitialisers()` | `LIFT_CONSTRUCTOR_INIT` | Move static initializer code to field declarations |
| `resugarRecords()` | `RECORD_TYPES` | Convert record bytecode to record syntax |

**Sources**: [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:39-95]()

### Phase 3: analyseTop and Passes 2-3

The `analyseTop()` method [src/org/benf/cfr/reader/entities/ClassFile.java:941-959]() orchestrates the final passes:

1. **Pass 2** (outer classes first): Handles inner class constructor arguments [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:161-168]() and synthetic accessors [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:127-134]().
2. **Type collection**: Calls `collectTypeUsages()` to gather all types used for import generation.
3. **Pass 3** (outer classes first): Removes redundant `super()` calls [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:109-116]() and boilerplate methods.

**Sources**: [src/org/benf/cfr/reader/entities/ClassFile.java:941-959](), [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java:109-176]()

---

## Decompiler Comments System

Throughout analysis, `ClassFile` collects decompiler comments to inform users of issues or assumptions:

| Comment | Trigger | Location |
|---------|---------|----------|
| `ILLEGAL_IDENTIFIERS` | Illegal Java identifiers in names | [src/org/benf/cfr/reader/entities/ClassFile.java:617-619]() |
| `RENAME_MEMBERS` | Duplicate member names need disambiguation | [src/org/benf/cfr/reader/entities/ClassFile.java:614-616]() |
| `CHECK_SEALED` | Sealed classes not supported by target version | [src/org/benf/cfr/reader/entities/ClassFile.java:239-239]() |
| `MULTI_VERSION` | Class appears in multiple JAR versions | [src/org/benf/cfr/reader/entities/ClassFile.java:346-348]() |

Comments are output at the beginning of class dumps via the dumper [src/org/benf/cfr/reader/entities/ClassFile.java:436-443]().

**Sources**: [src/org/benf/cfr/reader/entities/ClassFile.java:120-120](), [src/org/benf/cfr/reader/entities/ClassFile.java:422-443]()

---

## Additional Features

### Fake Methods

`ClassFile` supports dynamically-created "fake" methods via `FakeMethods` [src/org/benf/cfr/reader/entities/ClassFile.java:107-107](). These are used for switch lookup table accessor methods or other synthetic constructs. The `addFakeMethod()` method takes a key for deduplication and a factory function [src/org/benf/cfr/reader/entities/ClassFile.java:445-448]().

### Hidden Inner Classes

Inner classes can be marked as "hidden" if they represent generated structures like switch lookup tables [src/org/benf/cfr/reader/entities/ClassFile.java:130-130](). Hidden inner classes are not normally shown in output.

**Sources**: [src/org/benf/cfr/reader/entities/ClassFile.java:107-107](), [src/org/benf/cfr/reader/entities/ClassFile.java:130-130](), [src/org/benf/cfr/reader/entities/ClassFile.java:445-448](), [src/org/benf/cfr/reader/entities/ClassFile.java:494-496]()

---

# Page: Methods and Prototypes

# Methods and Prototypes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompilation-test/src/org/benf/cfr/test/MissingLineNumbersTest.java](decompilation-test/src/org/benf/cfr/test/MissingLineNumbersTest.java)
- [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java](src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/TypeAnnotationTransformer.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/TypeAnnotationTransformer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/AbstractConstructorInvokation.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/AbstractConstructorInvokation.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/AbstractMemberFunctionInvokation.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/AbstractMemberFunctionInvokation.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/DeclarationAnnotationHelper.java](src/org/benf/cfr/reader/bytecode/analysis/types/DeclarationAnnotationHelper.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/FormalTypeParameter.java](src/org/benf/cfr/reader/bytecode/analysis/types/FormalTypeParameter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaAnnotatedTypeIterator.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaAnnotatedTypeIterator.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java](src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototypeAnnotationsHelper.java](src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototypeAnnotationsHelper.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/TypeAnnotationHelper.java](src/org/benf/cfr/reader/bytecode/analysis/types/TypeAnnotationHelper.java)
- [src/org/benf/cfr/reader/entities/ClassFile.java](src/org/benf/cfr/reader/entities/ClassFile.java)
- [src/org/benf/cfr/reader/entities/Method.java](src/org/benf/cfr/reader/entities/Method.java)
- [src/org/benf/cfr/reader/entities/annotations/AnnotationTableTypeEntry.java](src/org/benf/cfr/reader/entities/annotations/AnnotationTableTypeEntry.java)
- [src/org/benf/cfr/reader/entities/attributes/TypePathPart.java](src/org/benf/cfr/reader/entities/attributes/TypePathPart.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/OverloadMethodSet.java](src/org/benf/cfr/reader/entities/classfilehelpers/OverloadMethodSet.java)
- [src/org/benf/cfr/reader/util/collections/ListFactory.java](src/org/benf/cfr/reader/util/collections/ListFactory.java)
- [src/org/benf/cfr/reader/util/output/BytecodeDumpConsumer.java](src/org/benf/cfr/reader/util/output/BytecodeDumpConsumer.java)
- [src/org/benf/cfr/reader/util/output/BytecodeTrackingDumper.java](src/org/benf/cfr/reader/util/output/BytecodeTrackingDumper.java)

</details>



## Purpose and Scope

This document describes how CFR represents and processes Java methods within class files, focusing on the `Method` entity and its associated `MethodPrototype` signature descriptor. It covers method parsing from bytecode, parameter generation, generic signature handling, and the special treatment of constructors and synthetic methods.

For information about analyzing method bodies, see [Op02: Stack Analysis and Exception Handling]() and [Op03: SSA Form and Control Flow](). For method dumping and output formatting, see [Output Formatting]().

## Method and MethodPrototype Entities

CFR separates method representation into two complementary entities: `Method` contains the complete method information including bytecode and attributes, while `MethodPrototype` encapsulates the reusable signature information.

### Code Entity Space: Method Structure
Title: Method and Prototype Relationships
```mermaid
graph TB
    subgraph "ClassFile Structure [org.benf.cfr.reader.entities.ClassFile]"
        ClassFile["ClassFile"]
        MethodList["List&lt;Method&gt; methods"]
        MethodsByName["Map&lt;String, List&lt;Method&gt;&gt;<br/>methodsByName"]
    end
    
    subgraph "Method Entity [org.benf.cfr.reader.entities.Method]"
        Method["Method"]
        AccessFlags["EnumSet&lt;AccessFlagMethod&gt;<br/>accessFlags"]
        Prototype["MethodPrototype<br/>methodPrototype"]
        CodeAttr["AttributeCode<br/>codeAttribute"]
        Attributes["AttributeMap<br/>attributes"]
        Visibility["Visibility hidden"]
        VariableNamer["VariableNamer<br/>variableNamer"]
    end
    
    subgraph "MethodPrototype [org.benf.cfr.reader.bytecode.analysis.types.MethodPrototype]"
        Proto["MethodPrototype"]
        Name["String name"]
        Args["List&lt;JavaTypeInstance&gt; args"]
        Result["JavaTypeInstance result"]
        FormalParams["List&lt;FormalTypeParameter&gt;<br/>formalTypeParameters"]
        ExceptionTypes["List&lt;JavaTypeInstance&gt;<br/>exceptionTypes"]
        ParameterLValues["List&lt;ParameterLValue&gt;<br/>parameterLValues"]
        Hidden["Set&lt;Integer&gt; hidden"]
        OriginalDesc["String originalDescriptor"]
    end
    
    ClassFile --> MethodList
    ClassFile --> MethodsByName
    MethodList --> Method
    Method --> AccessFlags
    Method --> Prototype
    Method --> CodeAttr
    Method --> Attributes
    Method --> Visibility
    Method --> VariableNamer
    
    Prototype --> Proto
    Proto --> Name
    Proto --> Args
    Proto --> Result
    Proto --> FormalParams
    Proto --> ExceptionTypes
    Proto --> ParameterLValues
    Proto --> Hidden
    Proto --> OriginalDesc
```
Sources: [src/org/benf/cfr/reader/entities/Method.java:45-104](), [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java:36-146](), [src/org/benf/cfr/reader/entities/ClassFile.java:106-108]()

### Method Entity

The `Method` class ([src/org/benf/cfr/reader/entities/Method.java:45]()) represents a complete method including its bytecode, attributes, and analysis state.

| Field | Type | Purpose |
|-------|------|---------|
| `accessFlags` | `EnumSet<AccessFlagMethod>` | Access modifiers (public, static, etc.) |
| `methodPrototype` | `MethodPrototype` | Signature information |
| `codeAttribute` | `AttributeCode` | Bytecode and local variable table |
| `attributes` | `AttributeMap` | Annotations, exceptions, signatures |
| `hidden` | `Visibility` | Whether method is hidden (synthetic, bridge, dead) |
| `isConstructor` | `MethodConstructor` | Constructor type flag |
| `variableNamer` | `VariableNamer` | Variable naming strategy |
| `localClasses` | `Map<JavaRefTypeInstance, String>` | Local classes defined in method |
| `isOverride` | `boolean` | Whether method overrides superclass method |

Sources: [src/org/benf/cfr/reader/entities/Method.java:81-103]()

### MethodPrototype Entity

The `MethodPrototype` class ([src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java:36]()) encapsulates the method signature, arguments, and generic type parameters. It is reusable and can be shared across method references.

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `String` | Method name |
| `args` | `List<JavaTypeInstance>` | Parameter types |
| `result` | `JavaTypeInstance` | Return type |
| `formalTypeParameters` | `List<FormalTypeParameter>` | Generic type parameters (`<T extends X>`) |
| `exceptionTypes` | `List<JavaTypeInstance>` | Declared exceptions |
| `hidden` | `Set<Integer>` | Hidden parameter indices |
| `instanceMethod` | `boolean` | Whether instance (non-static) method |
| `varargs` | `boolean` | Whether varargs method |
| `originalDescriptor` | `String` | Raw bytecode descriptor |
| `parameterLValues` | `List<ParameterLValue>` | Computed parameter variables |

Sources: [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java:63-86]()

## Method Parsing and Construction

Methods are parsed from bytecode during `ClassFile` construction. The parsing process extracts method metadata, attributes, and builds the initial `MethodPrototype`.

Title: Method Construction Data Flow
```mermaid
graph TB
    ByteData["ByteData<br/>(Method bytecode)"]
    Parse["Method Constructor [Method.java:105]"]
    
    subgraph "Parse Access Flags"
        AccessFlags["Read access_flags<br/>u2"]
        BuildFlags["AccessFlagMethod.build()"]
    end
    
    subgraph "Parse Name and Descriptor"
        NameIndex["Read name_index<br/>u2"]
        DescIndex["Read descriptor_index<br/>u2"]
        GetName["ConstantPool.getUTF8Entry()"]
        GetDesc["ConstantPool.getUTF8Entry()"]
    end
    
    subgraph "Parse Attributes"
        AttrCount["Read attributes_count<br/>u2"]
        BuildAttrs["ContiguousEntityFactory.build()"]
        CodeAttr["AttributeCode"]
        SigAttr["AttributeSignature"]
        ExcAttr["AttributeExceptions"]
    end
    
    subgraph "Build MethodPrototype"
        DetectConstructor["Detect constructor type"]
        ParseSignature["Parse signature/descriptor"]
        GenProto["generateMethodPrototype()"]
        FixEnumArgs["Fix enum constructor args"]
    end
    
    ByteData --> Parse
    Parse --> AccessFlags
    AccessFlags --> BuildFlags
    Parse --> NameIndex
    Parse --> DescIndex
    NameIndex --> GetName
    DescIndex --> GetDesc
    
    Parse --> AttrCount
    AttrCount --> BuildAttrs
    BuildAttrs --> CodeAttr
    BuildAttrs --> SigAttr
    BuildAttrs --> ExcAttr
    
    GetName --> DetectConstructor
    GetDesc --> DetectConstructor
    DetectConstructor --> ParseSignature
    SigAttr --> ParseSignature
    ParseSignature --> GenProto
    GenProto --> FixEnumArgs
```
Sources: [src/org/benf/cfr/reader/entities/Method.java:105-166](), [src/org/benf/cfr/reader/entities/ClassFile.java:197-213]()

### Bytecode Offsets

The `Method` constructor reads bytecode at fixed offsets:

```
Offset 0:  access_flags      (u2)
Offset 2:  name_index         (u2)
Offset 4:  descriptor_index   (u2)
Offset 6:  attributes_count   (u2)
Offset 8:  attributes         (variable length)
```
Sources: [src/org/benf/cfr/reader/entities/Method.java:81-85]()

### Constructor Type Detection

CFR distinguishes several constructor types based on method name and class flags:

Title: MethodConstructor Classification
```mermaid
graph TD
    CheckName["Check method name"]
    IsInit{"name == '&lt;init&gt;'?"}
    IsClinit{"name == '&lt;clinit&gt;'?"}
    IsEnum{"Class has ACC_ENUM?"}
    
    RegularMethod["MethodConstructor.NOT"]
    StaticInit["MethodConstructor.STATIC_CONSTRUCTOR"]
    EnumCtor["MethodConstructor.ENUM_CONSTRUCTOR"]
    RegularCtor["MethodConstructor.CONSTRUCTOR"]
    
    CheckName --> IsInit
    CheckName --> IsClinit
    IsInit -->|Yes| IsEnum
    IsEnum -->|Yes| EnumCtor
    IsEnum -->|No| RegularCtor
    IsInit -->|No| IsClinit
    IsClinit -->|Yes| StaticInit
    IsClinit -->|No| RegularMethod
```
Sources: [src/org/benf/cfr/reader/entities/Method.java:126-139]()

## MethodConstructor Types

The `MethodConstructor` enum defines different constructor categories, each with special handling requirements.

| Type | Is Constructor | Is Enum Constructor | Handling |
|------|---------------|---------------------|----------|
| `NOT` | false | false | Regular method |
| `STATIC_CONSTRUCTOR` | false | false | `<clinit>`, forced static |
| `CONSTRUCTOR` | true | false | Regular `<init>` |
| `RECORD_CANONICAL_CONSTRUCTOR` | true | false | Java 14+ record constructor |
| `ENUM_CONSTRUCTOR` | true | true | Enum `<init>` with synthetic args |
| `ECLIPSE_ENUM_CONSTRUCTOR` | true | true | Eclipse-style enum (declares args) |

Sources: [src/org/benf/cfr/reader/entities/Method.java:47-71]()

### Enum Constructor Special Handling

Enum constructors require special treatment because they have hidden synthetic parameters (name and ordinal) that are not visible in source code. CFR adds these arguments and marks them hidden if they are not already part of the signature.

Sources: [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java:104-125](), [src/org/benf/cfr/reader/entities/Method.java:280-286]()

## Parameter Generation

Parameters are generated lazily when needed for analysis or output. The process creates `LocalVariable` instances for each parameter with appropriate names and types.

Title: Parameter LValue Generation
```mermaid
graph TB
    Trigger["computeParameters() [MethodPrototype.java:381]"]
    
    subgraph "Instance Method Handling"
        IsInstance{"instanceMethod?"}
        AddThis["Add 'this' parameter<br/>at offset 0"]
        ForceName["variableNamer.forceName()<br/>(set to 'this')"]
    end
    
    subgraph "Synthetic Arguments"
        HasSynthetic{"Has syntheticArgs?"}
        LoopSynthetic["For each synthetic slot"]
        CreateSynth["Create LocalVariable<br/>HiddenReason.HiddenOuterReference"]
    end
    
    subgraph "Regular Arguments"
        LoopArgs["For each arg in args list"]
        GetIdent["Get Ident from slotToIdentMap"]
        CreateParam["Create ParameterLValue<br/>HiddenReason.NotHidden"]
    end
    
    subgraph "Capture Arguments"
        HasCapture{"Has syntheticCaptureArgs?"}
        LoopCapture["For each capture slot"]
        CreateCapture["Create LocalVariable<br/>HiddenReason.HiddenCapture"]
    end
    
    Store["Store in parameterLValues"]
    
    Trigger --> IsInstance
    IsInstance -->|Yes| AddThis
    AddThis --> ForceName
    IsInstance -->|No| HasSynthetic
    ForceName --> HasSynthetic
    
    HasSynthetic -->|Yes| LoopSynthetic
    LoopSynthetic --> CreateSynth
    HasSynthetic -->|No| LoopArgs
    
    LoopArgs --> GetIdent
    GetIdent --> CreateParam
    LoopArgs --> HasCapture
    
    HasCapture -->|Yes| LoopCapture
    LoopCapture --> CreateCapture
    HasCapture -->|No| Store
```
Sources: [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java:381-422]()

### Parameter Types

Each parameter is wrapped in a `ParameterLValue` with a `HiddenReason`:

| HiddenReason | Usage | Example |
|-------------|-------|---------|
| `NotHidden` | Regular visible parameters | Method arguments in source |
| `HiddenOuterReference` | Implicit outer `this` reference | Inner class constructors |
| `HiddenCapture` | Captured local variables | Anonymous class captures |

Sources: [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java:37-61]()

## Method Resolution and Overloading

CFR resolves method calls by matching prototypes against available methods in the class hierarchy.

### Overload Method Sets

For each method, CFR can compute the `OverloadMethodSet` containing all overloads with the same name. This set is used to determine if method calls require explicit type casts to maintain the correct overload selection after decompilation.

Sources: [src/org/benf/cfr/reader/entities/classfilehelpers/OverloadMethodSet.java:29-98](), [src/org/benf/cfr/reader/entities/ClassFile.java:657-717]()

### Method Resolution Flow
Title: Overload Resolution Logic
```mermaid
graph TB
    Invoke["AbstractMemberFunctionInvokation.getOverloadMethodSet()"]
    GetSet["MethodPrototype.getOverloadMethodSet()"]
    ClassLookup["ClassFile.getOverloadMethodSet(prototype)"]
    
    subgraph "Resolution [OverloadMethodSet.java]"
        CallsCorrect["callsCorrectEntireMethod(args, gtb)"]
        MatchLoop["Iterate allPrototypes"]
        TypeMatch["Check getArgType(x, actual)"]
    end
    
    Invoke --> GetSet
    GetSet --> ClassLookup
    ClassLookup --> CallsCorrect
    CallsCorrect --> MatchLoop
    MatchLoop --> TypeMatch
```
Sources: [src/org/benf/cfr/reader/entities/classfilehelpers/OverloadMethodSet.java:140-180](), [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/AbstractMemberFunctionInvokation.java:147-153]()

## Method Annotations and Type Annotations

CFR handles both standard method annotations and Java 8+ type annotations.

### Annotation Handling
- **Method Annotations**: Handled via `MethodPrototypeAnnotationsHelper.getMethodAnnotations()`.
- **Parameter Annotations**: Handled via `MethodPrototypeAnnotationsHelper.dumpParamType()`, which reconciles declaration annotations and type annotations.
- **Type Annotations**: The `TypeAnnotationTransformer` applies annotations to local variables and catch blocks during the Op04 phase.

Sources: [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototypeAnnotationsHelper.java:20-82](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/TypeAnnotationTransformer.java:32-144]()

## Method Visibility and Hiding

Methods can be hidden from output for various reasons tracked by the `Visibility` enum.

| State | Purpose |
|-------|---------|
| `Visible` | Normal method, displayed |
| `HiddenSynthetic` | Compiler-generated accessor |
| `HiddenBridge` | Bridge method for generics |
| `HiddenDeadCode` | Empty/boilerplate method |

Sources: [src/org/benf/cfr/reader/entities/Method.java:73-79]()

## Method Analysis Integration

Methods integrate with CFR's analysis pipeline through the `AttributeCode` and analysis results. The `getAnalysis()` method returns the `Op04StructuredStatement` representing the fully analyzed method body, triggering the pipeline if necessary.

Sources: [src/org/benf/cfr/reader/entities/Method.java:525-529]()

---

# Page: Fields and Name Resolution

# Fields and Name Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/BadCompareRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/BadCompareRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/ExpressionWildcardReplacingRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/ExpressionWildcardReplacingRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SealedClassChecker.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SealedClassChecker.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/ExpressionRewriterTransformer.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/ExpressionRewriterTransformer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/VariableNameTidier.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/VariableNameTidier.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/LValue.java](src/org/benf/cfr/reader/bytecode/analysis/parse/LValue.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/AbstractLValue.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/AbstractLValue.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/ArrayVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/ArrayVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StackSSALabel.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StackSSALabel.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/rewriters/LiteralRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/parse/rewriters/LiteralRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java](src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java)
- [src/org/benf/cfr/reader/bytecode/analysis/variables/Ident.java](src/org/benf/cfr/reader/bytecode/analysis/variables/Ident.java)
- [src/org/benf/cfr/reader/bytecode/analysis/variables/Keywords.java](src/org/benf/cfr/reader/bytecode/analysis/variables/Keywords.java)
- [src/org/benf/cfr/reader/bytecode/analysis/variables/VariableFactory.java](src/org/benf/cfr/reader/bytecode/analysis/variables/VariableFactory.java)
- [src/org/benf/cfr/reader/entities/AccessFlag.java](src/org/benf/cfr/reader/entities/AccessFlag.java)
- [src/org/benf/cfr/reader/entities/AccessFlagMethod.java](src/org/benf/cfr/reader/entities/AccessFlagMethod.java)
- [src/org/benf/cfr/reader/entities/ClassFileField.java](src/org/benf/cfr/reader/entities/ClassFileField.java)
- [src/org/benf/cfr/reader/entities/Field.java](src/org/benf/cfr/reader/entities/Field.java)
- [src/org/benf/cfr/reader/entities/attributes/AttributePermittedSubclasses.java](src/org/benf/cfr/reader/entities/attributes/AttributePermittedSubclasses.java)
- [src/org/benf/cfr/reader/entities/attributes/AttributeStackMapTable.java](src/org/benf/cfr/reader/entities/attributes/AttributeStackMapTable.java)
- [src/org/benf/cfr/reader/entityfactories/AttributeFactory.java](src/org/benf/cfr/reader/entityfactories/AttributeFactory.java)

</details>



## Purpose and Scope

This page documents how CFR represents fields within a class and resolves field names when multiple fields share the same name (field overloading by type). It covers the field representation, disambiguation strategies, and handling of illegal identifiers.

For information about field usage in expressions, see page 8.1. For synthetic field handling in inner classes, see page 10.3.

---

## Field Representation

CFR uses a two-layer representation for fields to separate raw bytecode data from analysis metadata.

### Raw Field to ClassFileField

```mermaid
graph LR
    subgraph "Bytecode Parsing"
        ByteData["ByteData<br/>(raw bytes)"]
        Field["Field<br/>(entities package)"]
    end
    
    subgraph "Analysis Layer"
        ClassFileField["ClassFileField<br/>(entities package)"]
        LiteralRewriter["LiteralRewriter<br/>(constant folding)"]
    end
    
    ByteData -->|"Field(raw, cp, version)"| Field
    Field -->|"wrap"| ClassFileField
    LiteralRewriter -->|"rewriteExpression"| ClassFileField
    
    ClassFileField -->|"stored in"| FieldsByName["fieldsByName<br/>Map structure"]
```

**Sources:** [src/org/benf/cfr/reader/entities/Field.java:62-92](), [src/org/benf/cfr/reader/entities/ClassFileField.java:20-29]()

The `Field` class handles the initial parsing of the `field_info` structure from the class file, including access flags, name, descriptor, and attributes like `ConstantValue` or `Signature` [src/org/benf/cfr/reader/entities/Field.java:62-92](). `ClassFileField` wraps this raw data and maintains analysis-time state, such as whether the field is hidden or is a synthetic reference to an outer class [src/org/benf/cfr/reader/entities/ClassFileField.java:9-18]().

### Field Type Resolution

The type of a field is determined by checking the `Signature` attribute first (for generics) and falling back to the descriptor [src/org/benf/cfr/reader/entities/Field.java:103-144]().

| Attribute | Role |
|-----------|------|
| `Descriptor` | Provides the raw JVM type (e.g., `Ljava/lang/String;`) |
| `Signature` | Provides generic type information (e.g., `Ljava/util/List<Ljava/lang/String;>;`) |

**Sources:** [src/org/benf/cfr/reader/entities/Field.java:103-144]()

---

## Name Resolution and Disambiguation

When multiple fields share the same name but have different types (common in obfuscated code), CFR applies disambiguation strategies.

### Disambiguation Strategy

CFR can trigger a renaming process if fields collide. If `disambiguate` is set to true on a `Field` object, its name is prefixed with a type-fix to ensure uniqueness [src/org/benf/cfr/reader/entities/Field.java:157-162]().

```java
public String getFieldName() {
    if (disambiguate) {
        return "var_" + ClassNameUtils.getTypeFixPrefix(getJavaTypeInstance()) + fieldName;
    }
    return fieldName;
}
```
**Sources:** [src/org/benf/cfr/reader/entities/Field.java:157-162]()

### Renaming during Tidying

The `VariableNameTidier` and related transformers perform a pass over the structured code to identify name collisions and rename variables to avoid hiding or clashing with keywords [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/VariableNameTidier.java:68-75]().

---

## Field Variable Types

In the expression tree (Op04), fields are represented as `LValue` implementations.

| Class | Description |
|-------|-------------|
| `FieldVariable` | Represents an instance field access (`object.field`). |
| `StaticVariable` | Represents a static field access (`Class.field`). |

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java:26-38](), [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java:19-39]()

### Static Field Access Disambiguation

`StaticVariable` tracks whether a field can be accessed via its simple name (within the owning class) or requires a fully qualified name (FQN) [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java:21-25](). This is controlled by the `knownSimple` flag [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java:70-76]().

---

## Synthetic Accessor Rewriting

CFR includes a `SyntheticAccessorRewriter` that identifies and inlines synthetic static methods used to access private fields from inner/outer classes [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java:58-67]().

### Accessor Matching

The rewriter uses a `WildcardMatch` system to identify patterns of code that correspond to standard synthetic accessors (getters, setters, incrementors) [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java:109-120]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        Accessor["Synthetic Accessor Method"]
        FieldAccess["Private Field Access"]
    end

    subgraph "Code Entity Space"
        SAR["SyntheticAccessorRewriter"]
        WM["WildcardMatch"]
        SFI["StaticFunctionInvokation"]
        FV["FieldVariable"]
    end

    Accessor -->|"analyzed by"| SAR
    SAR -->|"uses"| WM
    SFI -->|"rewritten to"| FV
    WM -->|"matches"| SFI
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java:82-94](), [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:37-57]()

---

## Constant Value Resolution

Fields with the `ConstantValue` attribute have their initial values resolved during construction.

1. The `AttributeConstantValue` is retrieved from the field's attribute map [src/org/benf/cfr/reader/entities/Field.java:76]().
2. The `TypedLiteral` is extracted from the Constant Pool [src/org/benf/cfr/reader/entities/Field.java:81]().
3. If the field type is smaller than an integer (e.g., `short`, `byte`), the literal is "shrunk" to the appropriate type [src/org/benf/cfr/reader/entities/Field.java:82-89]().
4. The `LiteralRewriter` is applied to `ClassFileField` to perform constant folding or replace literals with named constants (like `Integer.MAX_VALUE`) [src/org/benf/cfr/reader/entities/ClassFileField.java:20-29](), [src/org/benf/cfr/reader/bytecode/analysis/parse/rewriters/LiteralRewriter.java:36-50]().

**Sources:** [src/org/benf/cfr/reader/entities/Field.java:76-91](), [src/org/benf/cfr/reader/bytecode/analysis/parse/rewriters/LiteralRewriter.java:60-68]()

---

## Visibility and Access Flags

Field visibility is managed by `AccessFlag` objects parsed from the bytecode [src/org/benf/cfr/reader/entities/Field.java:64]().

| Flag | Impact on Resolution |
|------|----------------------|
| `ACC_SYNTHETIC` | Often indicates a field that should be hidden (e.g., `this$0`) [src/org/benf/cfr/reader/entities/ClassFileField.java:47-57](). |
| `ACC_STATIC` | Determines if the field is resolved as a `StaticVariable` [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java:19-25](). |
| `ACC_FINAL` | Influences whether CFR marks the resulting `LValue` as final [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java:62-69](). |

**Sources:** [src/org/benf/cfr/reader/entities/Field.java:55-56](), [src/org/benf/cfr/reader/entities/AccessFlag.java:1-20]()

---

# Page: Inner Classes

# Inner Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/IllegalGenericRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/IllegalGenericRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/InnerClassConstructorRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/InnerClassConstructorRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/RedundantSuperRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/RedundantSuperRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredExpressionStatement.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredExpressionStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java](src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/InnerClassInfo.java](src/org/benf/cfr/reader/bytecode/analysis/types/InnerClassInfo.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericBaseInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericBaseInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaIntersectionTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaIntersectionTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaWildcardTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaWildcardTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java](src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java)
- [src/org/benf/cfr/reader/entities/attributes/AttributeInnerClasses.java](src/org/benf/cfr/reader/entities/attributes/AttributeInnerClasses.java)
- [src/org/benf/cfr/reader/entities/attributes/AttributeSourceFile.java](src/org/benf/cfr/reader/entities/attributes/AttributeSourceFile.java)

</details>



This document describes how CFR detects, loads, and processes inner classes, including the removal of synthetic members, reconstruction of implicit outer class references, and the inference of staticness and anonymity from class attributes.

## Overview

Inner classes in Java require special handling during decompilation because the compiler introduces synthetic constructs that do not appear in source code. These artifacts must be identified and transformed back into their source representation:
- Implicit `this` references to outer class instances (e.g., `this$0`).
- Synthetic constructor parameters for outer class references and captured local variables.
- Synthetic "friend" constructors used for inner-to-inner access.
- Synthetic accessor methods (e.g., `access$000`) for private member access.
- Fields storing outer class references or captured variables.

---

## Inner Class Detection and Loading

### Attribute-Based Discovery

Inner class relationships are primarily discovered from the `InnerClasses` attribute (`AttributeInnerClasses`), which contains a list of `InnerClassAttributeInfo` entries.

```mermaid
graph TB
    subgraph "Class File Parsing"
        ClassFile["ClassFile"]
        Attributes["AttributeMap"]
        InnerClassAttr["AttributeInnerClasses [src/org/benf/cfr/reader/entities/attributes/AttributeInnerClasses.java:16]"]
        InfoList["List&lt;InnerClassAttributeInfo&gt;"]
    end
    
    subgraph "Inner Class Info Structure"
        Info["InnerClassAttributeInfo"]
        InnerType["innerClassInfo: JavaTypeInstance"]
        OuterType["outerClassInfo: JavaTypeInstance"]
        Flags["accessFlags: Set&lt;AccessFlag&gt;"]
        InnerName["innerName: String"]
    end
    
    subgraph "Loading & Storage"
        LoadMethod["loadInnerClasses()<br/>[src/org/benf/cfr/reader/entities/ClassFile.java:864]"]
        DCCommonState["DCCommonState"]
        InnerClassMap["innerClassesByTypeInfo<br/>Map&lt;JavaTypeInstance, Pair&lt;Info, ClassFile&gt;&gt;"]
    end
    
    ClassFile --> Attributes
    Attributes --> InnerClassAttr
    InnerClassAttr --> InfoList
    InfoList --> Info
    Info --> InnerType
    Info --> OuterType
    Info --> Flags
    Info --> InnerName
    
    ClassFile --> LoadMethod
    LoadMethod --> InfoList
    LoadMethod --> DCCommonState
    DCCommonState --> InnerClassMap
```

**Sources:** [src/org/benf/cfr/reader/entities/attributes/AttributeInnerClasses.java:16-91](), [src/org/benf/cfr/reader/entities/ClassFile.java:864-907]()

### Loading Process

The `loadInnerClasses` method in `ClassFile` performs the following logic:

1. **Retrieve inner class list**: Fetches data from `AttributeInnerClasses`. [src/org/benf/cfr/reader/entities/attributes/AttributeInnerClasses.java:53-91]()
2. **Filter for direct children**: CFR only processes inner classes where the current class is the immediate outer class. [src/org/benf/cfr/reader/entities/ClassFile.java:872-874]()
3. **Load via State**: Calls `dcCommonState.getClassFile(innerType)` to fetch the bytecode for the nested class. [src/org/benf/cfr/reader/entities/ClassFile.java:888]()
4. **Recursively load**: Nested inner classes trigger their own `loadInnerClasses()` call. [src/org/benf/cfr/reader/entities/ClassFile.java:902]()
5. **Mark Method-Scoped**: If `outerClassType` is null in the attribute, the class is marked as method-scoped or anonymous. [src/org/benf/cfr/reader/entities/attributes/AttributeInnerClasses.java:74-83]()

**Sources:** [src/org/benf/cfr/reader/entities/ClassFile.java:864-907](), [src/org/benf/cfr/reader/entities/attributes/AttributeInnerClasses.java:53-91]()

---

## Staticness and Anonymity Inference

Determining whether an inner class is `static` is critical. The `ACC_STATIC` flag in the `InnerClasses` attribute is the primary source, but CFR implements workarounds for compiler edge cases.

### Anonymous Class Static Inference

Java 9+ compilers occasionally omit the static flag for anonymous classes created in static contexts (JDK-8034044). CFR uses the `isInferredAnonymousStatic` method to resolve this:

1. **Check Version**: Inference is only active for Java 8+. [src/org/benf/cfr/reader/entities/ClassFile.java:814]()
2. **Find Enclosing Method**: Locates the `AttributeEnclosingMethod`. [src/org/benf/cfr/reader/entities/ClassFile.java:817]()
3. **Locate Method in Outer**: Searches the outer class for the specific method name and descriptor. [src/org/benf/cfr/reader/entities/ClassFile.java:837-843]()
4. **Verify Flags**: If the enclosing method is `static`, the anonymous class is inferred as static. [src/org/benf/cfr/reader/entities/ClassFile.java:844-845]()

**Sources:** [src/org/benf/cfr/reader/entities/ClassFile.java:806-849]()

---

## Constructor Parameter Handling

Inner class constructors receive synthetic parameters that CFR must hide to restore source-level signatures.

### Outer This Parameter

Non-static inner classes receive the outer class instance as the first parameter. CFR identifies this by scanning for a field assignment (e.g., `this.this$0 = param0`) in the constructor.

```mermaid
graph LR
    subgraph "JavaRefTypeInstance [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:25]"
        InnerClassInfo["InnerClassInfo [src/org/benf/cfr/reader/bytecode/analysis/types/InnerClassInfo.java:5]"]
        OuterClass["outerClass: JavaRefTypeInstance"]
    end
    
    subgraph "Detection Logic"
        FindOuter["findInnerClassOuterThis()"]
        HideParam["MethodPrototype.hide(0)"]
        MarkSynth["markSyntheticOuterRef()"]
    end
    
    InnerClassInfo --> OuterClass
    OuterClass --> FindOuter
    FindOuter --> HideParam
    FindOuter --> MarkSynth
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:25-58](), [src/org/benf/cfr/reader/bytecode/analysis/types/InnerClassInfo.java:5-35]()

### Signature vs Descriptor Mismatch

In inner classes, the generic `Signature` attribute often omits the synthetic outer `this` parameter, while the `Descriptor` includes it. CFR reconciles this in `Method.java`:

- **Detection**: If the descriptor argument count exceeds the signature argument count in an inner class constructor. [src/org/benf/cfr/reader/entities/Method.java:353-372]()
- **Correction**: CFR prepends the descriptor's first argument (the outer `this`) to the signature's argument list to ensure consistency. [src/org/benf/cfr/reader/entities/Method.java:307-312]()

**Sources:** [src/org/benf/cfr/reader/entities/Method.java:307-312](), [src/org/benf/cfr/reader/entities/Method.java:353-372]()

---

## Type Representation and Nesting

Inner classes are represented within the type system primarily via `JavaRefTypeInstance` and its associated `InnerClassInfo`.

### InnerClassInfo Interface

The `InnerClassInfo` interface provides metadata about a type's nesting status:

| Method | Purpose |
|--------|---------|
| `isInnerClass()` | Returns true if the type is nested. |
| `getOuterClass()` | Returns the `JavaRefTypeInstance` of the parent. |
| `isAnonymousClass()` | Identifies if the class is anonymous. |
| `isMethodScopedClass()` | Identifies if the class is defined inside a method. |
| `setHideSyntheticThis()` | Marks the synthetic `this$0` for removal during dumping. |

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/InnerClassInfo.java:5-35]()

### Nested Type Names

`JavaRefTypeInstance` handles the resolution of inner class names, often involving the `$` separator.

- **Standard Inner**: Parsed by splitting on `MiscConstants.INNER_CLASS_SEP_CHAR`. [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:41-55]()
- **Scala Edge Case**: Classes ending in `$` are treated as potential non-inner Scala classes. [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:44-49]()
- **Short Name Generation**: The `shortName` is derived from the substring following the outer class name. [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:70-80]()

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:34-81]()

---

## Synthetic Member Rewriting

### Accessor Inlining

When an inner class accesses a private member of its outer class (or vice versa), the compiler generates a synthetic static method (e.g., `access$000`). CFR identifies these patterns and inlines the original member access, removing the synthetic method call.

### Redundant Super Removal

Anonymous inner classes and certain nested classes may contain redundant `super()` calls (specifically to `java.lang.Object`). CFR's `RedundantSuperRewriter` identifies these and removes them from the structured output to match source-level brevity.

---

## Type System Integration

Inner classes interact with generics and annotations in complex ways.

### Annotated Inner Types

Annotations on nested types (e.g., `Outer.@TypeUse Inner`) require traversing the nesting hierarchy. `JavaRefTypeInstance.getAnnotatedInstance()` handles this:

1. **Iterate Outwards**: It traverses from the current inner class to the outermost class. [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:89-112]()
2. **Static Check**: Static nested classes cannot have annotated outer parts in the same way non-static inner classes can. [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:101-102]()
3. **Hierarchy Building**: Creates a linked structure of `Annotated` objects representing each level of nesting. [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:121-131]()

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:84-119]()

### Generic Type Binding

When an inner class is generic, its bindings may depend on the outer class. The `GenericTypeBinder` manages these mappings.

- **Identity Bindings**: Used when the decompiler needs to maintain placeholders. [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java:100-112]()
- **Binding Extraction**: `extractBaseBindings` ensures that generic parameters from the outer class are correctly associated with the inner class context. [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java:117-130]()

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java:100-130]()

---

# Page: Type System

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AnonymousClassConstructorRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AnonymousClassConstructorRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/IllegalGenericRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/IllegalGenericRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java](src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/BoundSuperCollector.java](src/org/benf/cfr/reader/bytecode/analysis/types/BoundSuperCollector.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java](src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericBaseInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericBaseInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaIntersectionTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaIntersectionTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaWildcardTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaWildcardTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java](src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java](src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java)

</details>



This page documents CFR's type system, which represents Java types at all levels of complexity from primitives to parameterized generics. The type system handles type inference during bytecode analysis, generic type binding and resolution, type hierarchy navigation, and import generation.

For information about how types are used in expressions, see [Expression System](#8). For method signatures and prototypes, see [Methods and Prototypes](#5.2).

## Purpose and Scope

CFR's type system serves three primary functions:

1.  **Type Representation**: Models the complete Java type hierarchy including primitives, reference types, arrays, generics, wildcards, and intersection types.
2.  **Type Inference**: Dynamically tracks and refines types during bytecode analysis using `InferredJavaType` with sophisticated clash resolution.
3.  **Generic Type Resolution**: Binds generic type parameters to concrete types through `GenericTypeBinder` and manages type hierarchies via `BindingSuperContainer`.

The type system is pervasive throughout CFR, used by the bytecode analysis pipeline ([Bytecode Analysis Pipeline](#4)), expression evaluation ([Expression System](#8)), and output generation ([Output Generation](#9)).

## Type Hierarchy

### Core Type Interface

The `JavaTypeInstance` interface defines the contract for all types in CFR.

Title: JavaTypeInstance Hierarchy
```mermaid
graph TB
    subgraph "Code Entity Space"
        JavaTypeInstance["JavaTypeInstance<br/>(interface)"]
        
        RawJavaType["RawJavaType<br/>(enum)"]
        JavaRefTypeInstance["JavaRefTypeInstance<br/>(class)"]
        JavaArrayTypeInstance["JavaArrayTypeInstance<br/>(class)"]
        JavaGenericBaseInstance["JavaGenericBaseInstance<br/>(interface)"]
        JavaIntersectionTypeInstance["JavaIntersectionTypeInstance<br/>(class)"]
        
        JavaGenericRefTypeInstance["JavaGenericRefTypeInstance"]
        JavaGenericPlaceholderTypeInstance["JavaGenericPlaceholderTypeInstance"]
        JavaWildcardTypeInstance["JavaWildcardTypeInstance"]
    end

    JavaTypeInstance --> RawJavaType
    JavaTypeInstance --> JavaRefTypeInstance
    JavaTypeInstance --> JavaArrayTypeInstance
    JavaTypeInstance --> JavaIntersectionTypeInstance
    JavaTypeInstance --> JavaGenericBaseInstance
    
    JavaGenericBaseInstance --> JavaGenericRefTypeInstance
    JavaGenericBaseInstance --> JavaGenericPlaceholderTypeInstance
    JavaGenericBaseInstance --> JavaWildcardTypeInstance
    
    JavaGenericRefTypeInstance -.-> |"wraps"| JavaRefTypeInstance
```
**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java:11-100](), [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericBaseInstance.java:1-22]()

| Method | Purpose |
| :--- | :--- |
| `getStackType()` | Returns JVM stack type (INT, LONG, FLOAT, DOUBLE, REF, VOID) via `StackType` [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java:17]() |
| `isComplexType()` | Whether this is a reference type vs primitive [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java:19]() |
| `getDeGenerifiedType()` | Strips all generic information (e.g., `Set<Set<?>>` → `Set`) [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java:41]() |
| `getRawName()` | Returns fully qualified type name [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java:53]() |
| `getBindingSupers()` | Returns type hierarchy information via `BindingSuperContainer` [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java:61]() |
| `implicitlyCastsTo()` | Tests assignment compatibility per JLS 5.1.2 [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java:63]() |

### Primitive Types: RawJavaType

`RawJavaType` is an enum representing Java's primitive types plus special internal types used during analysis [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java:19-32]().

Each primitive type knows its JVM `StackType`, boxed name, and valid integer ranges for narrowing (e.g., `BYTE` ranges from -128 to 127) [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java:21-24](). It handles implicit casting rules (e.g., `CHAR` to `INT`) via a static `implicitCasts` map [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java:48-54]().

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java:19-188]()

### Reference Types: JavaRefTypeInstance

`JavaRefTypeInstance` represents classes and interfaces. It manages:
*   **Inner Class Detection**: Automatically detects inner classes by looking for `$` separators and populates `InnerClassInfo` [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:41-55]().
*   **Type Hierarchy**: Lazily loads and caches `BindingSuperContainer` to track inheritance [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:32]().
*   **Annotations**: Supports type-use annotations via `getAnnotatedInstance()` [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:84-119]().

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:25-120]()

### Array Types: JavaArrayTypeInstance

`JavaArrayTypeInstance` wraps any `JavaTypeInstance` with a specific number of dimensions [src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java:18-25](). It supports:
*   **Varargs**: Can be tweaked to report as varargs for method parameters [src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java:31-38]().
*   **Recursive Stripping**: Can remove one or all dimensions to find the underlying element type [src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java:158-168]().

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java:17-228]()

## Generic Types and Binding

### JavaGenericRefTypeInstance

Represents parameterized types (e.g., `List<String>`). It wraps a `JavaRefTypeInstance` and a list of type arguments [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java:28-32]().
*   **Binding**: The `getBoundInstance()` method uses a `GenericTypeBinder` to replace placeholders with concrete types [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java:164-173]().
*   **Wildcard Detection**: Checks for the presence of wildcards (e.g., `? extends T`) [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java:146-151]().

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java:25-186]()

### JavaGenericPlaceholderTypeInstance

Represents type variables (e.g., `T`). It tracks the class/method scope where it was defined using a `ConstantPool` reference [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java:19-27]().
*   **Foreign Detection**: `hasForeignUnbound()` determines if a placeholder is valid in the current context or if it belongs to an outer class/method, which helps in de-obfuscation and erasure decisions [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java:104-114]().

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java:18-245]()

### GenericTypeBinder

`GenericTypeBinder` is the engine for resolving generics. It maintains a mapping from parameter names to `JavaTypeInstance` [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java:16]().

Title: Generic Binding Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        MethodCall["Call: List&lt;String&gt; x = method(str)"]
        Inference["Inference: T must be String"]
    end

    subgraph "Code Entity Space"
        GenericTypeBinder["GenericTypeBinder<br/>nameToBoundType"]
        Placeholder["JavaGenericPlaceholderTypeInstance<br/>'T'"]
        BoundType["JavaRefTypeInstance<br/>'String'"]
    end

    MethodCall --> |"triggers"| GenericTypeBinder
    GenericTypeBinder --> |"maps"| Placeholder
    Placeholder --> |"to"| BoundType
    GenericTypeBinder --> |"getBindingFor()"| Inference
```
**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java:15-111](), [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java:41-43]()

## Type Inference and Resolution

### InferredJavaType: Dynamic Tracking

`InferredJavaType` allows multiple expressions to share a single type pointer. As bytecode analysis progresses, the type can be "tightened" or refined [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:15-38]().

It uses an internal delegation model (`IJTInternal`) [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:71-109]():
*   **Implementation**: `IJTInternal_Impl` holds the actual type and its source (e.g., `LITERAL`, `FUNCTION`) [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:441-465]().
*   **Clash Handling**: `IJTInternal_Clash` is created when incompatible types meet (e.g., a variable used as both `Integer` and `String`). It attempts to find a common supertype using `getMatches()` [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:111-155]().

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:15-187]()

### Type Clash Resolution

The `collapseTypeClash()` method implements the logic for finding the least common supertype [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:190-204](). It uses `BindingSuperContainer` to find the intersection of all superclasses and interfaces of the clashing types [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:133-155]().

For details, see [Type Inference and Resolution](#6.3).

## Type Hierarchy Management

### BindingSuperContainer

`BindingSuperContainer` maps a class to all its superclasses and interfaces, preserving generic bindings [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java:10-24](). It categorizes relationships into `IDENTITY`, `EXTENSION`, or `INTERFACE` [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java:12-16]().

This is critical for:
*   **Assignment Checks**: `containsBase()` checks if a type is assignable to another [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java:55-58]().
*   **Anonymous Class Naming**: `getMostLikelyAnonymousType()` identifies the best base type to display for an anonymous class [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java:75-92]().

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java:10-102]()

### Integration with Constructor Analysis

The type system works with `CreationCollector` to resolve types during object instantiation [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:38-70](). For anonymous inner classes, `ConstructorInvokationAnonymousInner` uses the type system to reconcile arguments passed to the base constructor versus captured variables [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:141-151]().

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:133-160](), [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java:61-92]()

***

For detailed information on specific subsystems, see the child pages:
*   [Type Hierarchy](#6.1) — Detailed documentation of `JavaTypeInstance` implementations.
*   [Generic Types and Binding](#6.2) — Deep dive into `GenericTypeBinder` and placeholders.
*   [Type Inference and Resolution](#6.3) — Technical details of the `InferredJavaType` delegation and clash logic.
*   [Type Usage and Imports](#6.4) — How types are collected for import generation and hierarchy management.

---

# Page: Type Hierarchy

# Type Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/IllegalGenericRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/IllegalGenericRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchPatternRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchPatternRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/LocalUsageCheck.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/LocalUsageCheck.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/LocalUsageRemover.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/LocalUsageRemover.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/literal/TypedLiteral.java](src/org/benf/cfr/reader/bytecode/analysis/parse/literal/TypedLiteral.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java](src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericBaseInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericBaseInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaIntersectionTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaIntersectionTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaWildcardTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaWildcardTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java](src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/TypeConstants.java](src/org/benf/cfr/reader/bytecode/analysis/types/TypeConstants.java)
- [src/org/benf/cfr/reader/entities/bootstrap/KnownBootstraps.java](src/org/benf/cfr/reader/entities/bootstrap/KnownBootstraps.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/SwitchClassHelper.java](src/org/benf/cfr/reader/entities/classfilehelpers/SwitchClassHelper.java)
- [src/org/benf/cfr/reader/util/ClassFileVersion.java](src/org/benf/cfr/reader/util/ClassFileVersion.java)

</details>



This document describes CFR's type system architecture, which models all Java types through a unified hierarchy rooted at `JavaTypeInstance`. This includes primitive types, reference types (classes/interfaces), arrays, and the complete generic type system including type variables, wildcards, and bounded types. The type hierarchy is fundamental to CFR's analysis pipeline, enabling type inference, method resolution, and accurate decompilation of generic code.

## Root Type Interface: JavaTypeInstance

`JavaTypeInstance` is the root interface for all types in CFR's type system. Every type in the decompiled code—whether primitive, reference, array, or generic—implements this interface.

Title: JavaTypeInstance Core Interface
```mermaid
graph TB
    JavaTypeInstance["JavaTypeInstance<br/>(Root Interface)"]
    
    subgraph "Core Methods"
        Stack["getStackType()<br/>StackType enum"]
        Raw["getRawName()<br/>String representation"]
        Array["getNumArrayDimensions()<br/>Array depth"]
        Degeneric["getDeGenerifiedType()<br/>Strip generics"]
        Cast["implicitlyCastsTo()<br/>Type compatibility"]
    end
    
    subgraph "Metadata"
        Inner["getInnerClassHereInfo()<br/>Inner class info"]
        Binding["getBindingSupers()<br/>Inheritance hierarchy"]
        Annotated["getAnnotatedInstance()<br/>Type annotations"]
    end
    
    JavaTypeInstance --> Stack
    JavaTypeInstance --> Raw
    JavaTypeInstance --> Array
    JavaTypeInstance --> Degeneric
    JavaTypeInstance --> Cast
    JavaTypeInstance --> Inner
    JavaTypeInstance --> Binding
    JavaTypeInstance --> Annotated
```

**Key Responsibilities:**

- **Stack Type Mapping**: [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java:17-17]() - Returns the JVM stack type (`INT`, `LONG`, `FLOAT`, `DOUBLE`, `REF`, `VOID`) via `StackType` enum.
- **Type Identity**: [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java:53-55]() - Provides raw name and uniqueness through `getRawName()`.
- **Array Support**: [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java:32-51]() - Handles array dimensions via `getNumArrayDimensions()` and stripping via `getArrayStrippedType()`.
- **Type Compatibility**: [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java:63-70]() - Implements casting rules via `implicitlyCastsTo()`, `impreciseCanCastTo()`, and `correctCanCastTo()`.
- **Generic Handling**: [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java:41-41]() - `getDeGenerifiedType()` strips all generic information.
- **Hierarchy Information**: [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java:59-61]() - Inner class metadata and supertype bindings via `getBindingSupers()`.

**Important Methods:**

| Method | Purpose | Returns |
|--------|---------|---------|
| `getStackType()` | JVM stack slot type | `StackType` enum value |
| `getRawName()` | Fully qualified type name | String like `"java.util.List"` |
| `getDeGenerifiedType()` | Strip generics completely | `List<String>` → `List` |
| `implicitlyCastsTo()` | Check assignability | Boolean, respects Java casting rules |
| `getBindingSupers()` | Get inheritance hierarchy | `BindingSuperContainer` with all supertypes |
| `getAnnotatedInstance()` | Get annotation wrapper | `JavaAnnotatedTypeInstance` for type annotations |

Sources: [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java:1-101]()

## Simple Types: RawJavaType

`RawJavaType` is an enum that represents Java's primitive types plus special types used during analysis. It directly implements `JavaTypeInstance`.

Title: RawJavaType Enumeration
```mermaid
graph TB
    RawJavaType["RawJavaType (enum)"]
    
    subgraph "Primitive Types"
        BOOLEAN["BOOLEAN<br/>stackType: INT"]
        BYTE["BYTE<br/>stackType: INT"]
        CHAR["CHAR<br/>stackType: INT"]
        SHORT["SHORT<br/>stackType: INT"]
        INT["INT<br/>stackType: INT"]
        LONG["LONG<br/>stackType: LONG"]
        FLOAT["FLOAT<br/>stackType: FLOAT"]
        DOUBLE["DOUBLE<br/>stackType: DOUBLE"]
    end
    
    subgraph "Special Types"
        VOID["VOID<br/>stackType: VOID"]
        NULL["NULL<br/>stackType: REF"]
        REF["REF<br/>stackType: REF"]
        RETURNADDRESS["RETURNADDRESS<br/>stackType: RETURNADDRESS"]
    end
    
    subgraph "Boxing Support"
        Boxing["boxingTypes map<br/>int → Integer<br/>boolean → Boolean<br/>etc."]
    end
    
    RawJavaType --> BOOLEAN
    RawJavaType --> BYTE
    RawJavaType --> CHAR
    RawJavaType --> SHORT
    RawJavaType --> INT
    RawJavaType --> LONG
    RawJavaType --> FLOAT
    RawJavaType --> DOUBLE
    RawJavaType --> VOID
    RawJavaType --> NULL
    RawJavaType --> REF
    RawJavaType --> RETURNADDRESS
    
    RawJavaType --> Boxing
```

**Primitive Type Details:**

Each primitive type constant is defined with specific metadata: [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java:20-27]()

- **name**: Display name (e.g., `"int"`, `"boolean"`)
- **suggestedVarName**: Variable name prefix (e.g., `"n"` for int, `"bl"` for boolean)
- **stackType**: JVM stack type classification (e.g., `StackType.INT`)
- **boxedName**: Corresponding wrapper class name (e.g., `TypeConstants.boxingNameInt`)
- **isNumber**: Whether it's a numeric type (for `Number` superclass compatibility)
- **intMin/intMax**: For range checking on integer types [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java:159-161]()

**Boxing and Unboxing:**

The static initializer builds lookup tables: [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java:48-64]()
- `boxingTypes`: Maps wrapper class names to primitive types via `getUnboxedTypeFor()` [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java:66-69]().
- `implicitCasts`: Maps primitive types to types they can implicitly cast to [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java:49-54]().
- `podLookup`: Maps type names to enum constants for quick lookup via `getPodNamedType()` [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java:71-73]().

**Implicit Casting Rules:** [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java:49-54]()

The static initializer defines Java's primitive widening conversions:
- `byte` → `short`, `int`, `long`, `float`, `double`
- `short` → `int`, `long`, `float`, `double`
- `char` → `int`, `long`, `float`, `double`
- `int` → `long`, `float`, `double`
- `long` → `float`, `double`
- `float` → `double`

Sources: [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java:1-328](), [src/org/benf/cfr/reader/bytecode/analysis/types/TypeConstants.java:57-64]()

## Reference Types: JavaRefTypeInstance

`JavaRefTypeInstance` represents Java reference types—classes and interfaces. It handles everything from `Object` to user-defined classes and inner classes.

Title: JavaRefTypeInstance Implementation
```mermaid
graph TB
    JavaRefTypeInstance["JavaRefTypeInstance"]
    
    subgraph "Core State"
        className["className: String<br/>(fully qualified)"]
        shortName["shortName: String<br/>(display name)"]
        innerClassInfo["innerClassInfo: InnerClassInfo<br/>(inner class metadata)"]
        dcCommonState["dcCommonState: DCCommonState"]
        cachedBindingSupers["cachedBindingSupers: BindingSuperContainer"]
    end
    
    subgraph "Inner Class Logic"
        RefTypeInnerClassInfo["RefTypeInnerClassInfo"]
        outerClass["outerClass: JavaRefTypeInstance"]
    end
    
    JavaRefTypeInstance --> className
    JavaRefTypeInstance --> shortName
    JavaRefTypeInstance --> innerClassInfo
    JavaRefTypeInstance --> dcCommonState
    JavaRefTypeInstance --> cachedBindingSupers
    
    innerClassInfo --> RefTypeInnerClassInfo
    RefTypeInnerClassInfo --> outerClass
```

**Construction and Caching:**

[src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:34-58]() - Constructor handles inner class detection:
- Checks for `MiscConstants.INNER_CLASS_SEP_STR` (`$`) in class name.
- Extracts outer class name and creates reference using `dcCommonState.getClassCache().getRefClassFor(outer)`.
- Stores as `RefTypeInnerClassInfo` if it's an inner class.

**Supertype Hierarchy:**

[src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:368-382]() - `getBindingSupers()`:
- Returns cached `BindingSuperContainer` with all superclasses and interfaces.
- Lazy initialization: loads from `ClassFile` on first access.
- Caches result to avoid repeated ClassFile lookups.

**Type Constants:**

CFR defines common types as constants to avoid redundant lookups: [src/org/benf/cfr/reader/bytecode/analysis/types/TypeConstants.java:26-55]()
- `OBJECT`, `STRING`, `CLASS`, `ENUM`, `THROWABLE`, etc.
- `INTEGER`, `LONG`, `DOUBLE` (Boxing types) [src/org/benf/cfr/reader/bytecode/analysis/types/TypeConstants.java:67-72]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:1-639](), [src/org/benf/cfr/reader/bytecode/analysis/types/TypeConstants.java:1-80]()

## Array Types: JavaArrayTypeInstance

`JavaArrayTypeInstance` represents Java array types with any number of dimensions wrapping any underlying type.

Title: JavaArrayTypeInstance Structure
```mermaid
graph TB
    JavaArrayTypeInstance["JavaArrayTypeInstance"]
    
    subgraph "Core State"
        dimensions["dimensions: int"]
        underlyingType["underlyingType: JavaTypeInstance"]
        cachedDegenerified["cachedDegenerifiedType: JavaTypeInstance"]
    end
    
    subgraph "Operations"
        getArrayStrippedType["getArrayStrippedType()"]
        removeAnArrayIndirection["removeAnArrayIndirection()"]
        getNumArrayDimensions["getNumArrayDimensions()"]
    end
    
    JavaArrayTypeInstance --> dimensions
    JavaArrayTypeInstance --> underlyingType
    JavaArrayTypeInstance --> getArrayStrippedType
    JavaArrayTypeInstance --> removeAnArrayIndirection
    JavaArrayTypeInstance --> getNumArrayDimensions
```

**Key Operations:**

- **Stripping Dimensions**: `getArrayStrippedType()` [src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java:158-163]() recursively finds the base element type.
- **Indirection Removal**: `removeAnArrayIndirection()` [src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java:200-204]() reduces dimensions by 1, used for array access indexing.
- **Varargs Support**: `getVarArgTweak()` [src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java:31-38]() creates a short-lived instance where `isVarArgs()` returns true for method parameter dumping.

Sources: [src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java:1-265]()

## Generic Type System

CFR implements support for Java generics via `JavaGenericBaseInstance` and specialized implementations.

### JavaGenericBaseInstance Interface

This interface extends `JavaTypeInstance` with generic-specific capabilities: [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericBaseInstance.java:8-22]()
- `getBoundInstance(GenericTypeBinder)`: Resolves type parameters using provided bindings.
- `tryFindBinding(JavaTypeInstance, GenericTypeBinder)`: Attempts to infer bindings by matching against a concrete type.
- `hasUnbound()`: Checks for unresolved parameters.

### Generic Implementations

| Class | Purpose | Code Pointer |
|-------|---------|--------------|
| `JavaGenericRefTypeInstance` | Parameterized types (e.g., `List<String>`) | [JavaGenericRefTypeInstance.java:25]() |
| `JavaGenericPlaceholderTypeInstance` | Type variables (e.g., `T`, `E`) | [JavaGenericPlaceholderTypeInstance.java:18]() |
| `JavaWildcardTypeInstance` | Wildcard types (e.g., `? extends X`) | [JavaWildcardTypeInstance.java:19]() |

**Generic Type Binder:**

The `GenericTypeBinder` class manages the mapping between type parameter names (Strings) and their bound types: [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java:15-16]()
- `bind()`: Creates bindings from method/class signatures and arguments [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java:38-41]().
- `extractBindings()`: Infers bindings by comparing an unbound generic against a potentially bound type [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java:133-137]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericBaseInstance.java:1-23](), [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java:1-380](), [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java:1-259](), [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java:1-150]()

## Type Annotation Support

CFR supports Java type annotations via `JavaAnnotatedTypeInstance`. Each type implementation provides a way to wrap itself in an annotated variant.

Title: Type Annotation Mapping
```mermaid
graph TB
    JavaTypeInstance["JavaTypeInstance"] -- "getAnnotatedInstance()" --> JavaAnnotatedTypeInstance["JavaAnnotatedTypeInstance"]
    
    subgraph "Implementations"
        RefAnnotated["JavaRefTypeInstance.Annotated"]
        ArrayAnnotated["JavaArrayTypeInstance.Annotated"]
        RawAnnotated["RawJavaType.Annotated"]
    end
    
    JavaAnnotatedTypeInstance --> RefAnnotated
    JavaAnnotatedTypeInstance --> ArrayAnnotated
    JavaAnnotatedTypeInstance --> RawAnnotated
    
    subgraph "Navigation"
        Iterator["JavaAnnotatedTypeIterator"]
        apply["apply(AnnotationTableEntry)"]
    end
    
    JavaAnnotatedTypeInstance -- "pathIterator()" --> Iterator
    Iterator --> apply
```

**Annotation Placement Logic:**

- **Reference Types**: Handles nested class annotation placement (JLS 9.7.4) [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:84-119]().
- **Arrays**: Tracks annotations per dimension [src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java:40-50]().
- **Iteration**: `JavaAnnotatedTypeIterator` [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:136-138]() allows the decompiler to "walk" into complex types (nested, parameterized, array) to place annotations at the correct JVM `type_path`.

Sources: [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:84-209](), [src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java:40-97](), [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java:105-129]()

## Literal Type Representation

Literals in CFR are wrapped in `TypedLiteral`, which associates a value with an `InferredJavaType`.

Title: TypedLiteral and LiteralType
```mermaid
graph TB
    TypedLiteral["TypedLiteral"]
    LiteralType["LiteralType (enum)"]
    
    subgraph "Supported Literals"
        Integer["Integer"]
        Long["Long"]
        String["String"]
        NullObject["NullObject"]
        Class["Class"]
        MethodHandle["MethodHandle"]
    end
    
    TypedLiteral --> LiteralType
    LiteralType --> Integer
    LiteralType --> Long
    LiteralType --> String
    LiteralType --> NullObject
    LiteralType --> Class
    LiteralType --> MethodHandle
```

**Literal Formatting:**

- **Integers/Longs**: Can be formatted as Hex if they match certain patterns (e.g., RGB colors) via `hexTest()` [src/org/benf/cfr/reader/bytecode/analysis/parse/literal/TypedLiteral.java:161-176]().
- **Booleans**: Represented as `Integer` 0/1 in bytecode; `boolName()` converts them to `"true"`/`"false"` [src/org/benf/cfr/reader/bytecode/analysis/parse/literal/TypedLiteral.java:146-159]().
- **Characters**: Handled as integers with special escape sequences in `charName()` [src/org/benf/cfr/reader/bytecode/analysis/parse/literal/TypedLiteral.java:114-144]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/parse/literal/TypedLiteral.java:22-191]()

---

# Page: Generic Types and Binding

# Generic Types and Binding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AnonymousClassConstructorRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AnonymousClassConstructorRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/IllegalGenericRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/IllegalGenericRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java](src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/BoundSuperCollector.java](src/org/benf/cfr/reader/bytecode/analysis/types/BoundSuperCollector.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java](src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericBaseInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericBaseInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaIntersectionTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaIntersectionTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaWildcardTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaWildcardTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java](src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java](src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java)

</details>



This document describes CFR's representation and resolution of Java generic types. It covers the type hierarchy for generics (parameterized types, type variables, and wildcards), the `GenericTypeBinder` system that resolves type parameters to concrete types, and the binding process used during method invocation analysis.

For information about the broader type system including primitive types and reference types, see [6.1 Type Hierarchy](). For type inference and the `InferredJavaType` system, see [6.3 Type Inference and Resolution]().

## Generic Type Hierarchy

CFR represents generic types through a hierarchy of classes that implement the `JavaGenericBaseInstance` interface. This interface extends `JavaTypeInstance` with additional methods specific to generic type handling.

### Core Generic Type Classes

| Class | Represents | Example |
|-------|------------|---------|
| `JavaGenericRefTypeInstance` | Parameterized reference types | `List<String>`, `Map<K, V>` |
| `JavaGenericPlaceholderTypeInstance` | Type variables / Formals | `T`, `K`, `V` |
| `JavaWildcardTypeInstance` | Wildcards with bounds | `? extends X`, `? super Y` |
| `JavaIntersectionTypeInstance` | Intersection types | `T extends A & B` |

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericBaseInstance.java:1-23](), [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java:11-100]()

### JavaGenericBaseInstance Interface

The `JavaGenericBaseInstance` interface defines the contract for all generic types:

| Method | Purpose |
|--------|---------|
| `getBoundInstance(GenericTypeBinder)` | Apply type parameter bindings to produce a concrete type |
| `tryFindBinding(JavaTypeInstance, GenericTypeBinder)` | Extract type parameter bindings by comparing with a concrete type |
| `hasUnbound()` | Check if the type contains unbound type parameters |
| `hasL01Wildcard()` | Check if the type contains top-level wildcards |
| `hasForeignUnbound(ConstantPool, ...)` | Check if unbound parameters come from a different context |
| `getGenericTypes()` | Get the list of type arguments |

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericBaseInstance.java:8-22]()

## Generic Reference Types

`JavaGenericRefTypeInstance` represents parameterized types. It wraps a raw `JavaRefTypeInstance` with a list of type arguments.

### Structure and Components

Title: JavaGenericRefTypeInstance Composition
```mermaid
graph LR
    subgraph "Code Entity Space"
        G["JavaGenericRefTypeInstance"]
        R["typeInstance: JavaRefTypeInstance"]
        L["genericTypes: List&lt;JavaTypeInstance&gt;"]
        U["hasUnbound: boolean"]
    end

    G --> R
    G --> L
    G --> U
    
    L -.-> P["JavaGenericPlaceholderTypeInstance"]
    L -.-> W["JavaWildcardTypeInstance"]
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java:25-48]()

### Binding Application

When `getBoundInstance()` is called, it applies the binder to each type argument. The implementation iterates through each generic type and calls `genericTypeBinder.getBindingFor(genericType)`.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java:164-173]()

### Binding Extraction

The `tryFindBinding()` method compares this generic type with another type to extract bindings. If both are `JavaGenericRefTypeInstance` with matching sizes, it recursively extracts bindings from corresponding type arguments.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java:176-192]()

## Type Variables (Placeholders)

`JavaGenericPlaceholderTypeInstance` represents type variables declared in generic class or method signatures.

### Placeholder Structure

Title: Generic Placeholder Definition
```mermaid
graph TB
    subgraph "Natural Language Space"
        T["Type Variable 'T'"]
        Ctx["Declaration Context"]
        Constraint["Upper Bound"]
    end

    subgraph "Code Entity Space"
        P["JavaGenericPlaceholderTypeInstance"]
        CN["className: String"]
        CP["cp: ConstantPool"]
        B["bound: JavaTypeInstance"]
    end

    T --- CN
    Ctx --- CP
    Constraint --- B
    P --> CN
    P --> CP
    P --> B
```

**Key Fields:**
- `className`: The name of the type parameter (e.g., "T").
- `cp`: The `ConstantPool` from where this placeholder was defined, used to detect foreign unbound parameters.
- `bound`: The upper bound constraint (e.g., `T extends Number`).

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java:18-33]()

### Binding Resolution

Placeholders delegate to the binder via `genericTypeBinder.getBindingFor(this)`. When extracting bindings, they call `target.suggestBindingFor(className, other)`.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java:41-43](), [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java:120-123]()

## Wildcard Types

`JavaWildcardTypeInstance` represents Java wildcards like `? extends Number` or `? super String`.

### Wildcard Structure

- `wildcardType`: An enum (EXTENDS, SUPER).
- `underlyingType`: The bound of the wildcard.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/JavaWildcardTypeInstance.java:19-26]()

### Binding Behavior

Wildcards have special binding behavior. When `getBoundInstance()` is called, the wildcard returns the bound instance of the underlying type, effectively stripping the wildcard wrapper if it is a `JavaGenericBaseInstance`.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/JavaWildcardTypeInstance.java:28-36]()

## GenericTypeBinder System

The `GenericTypeBinder` class manages the resolution of type parameters to concrete types. It maintains a map from type parameter names to their bound types.

### Factory Methods

| Method | Purpose |
|--------|---------|
| `createEmpty()` | Create an empty binder. [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java:23-25]() |
| `bind(...)` | Create binder from method invocation context, matching formal parameters with actual arguments. [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java:38-98]() |
| `buildIdentityBindings(...)` | Create identity bindings where each placeholder maps to itself. [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java:100-112]() |
| `extractBindings(...)` | Extract bindings by comparing unbound and bound types. [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java:133-137]() |
| `extractBaseBindings(...)` | Handles cases where types aren't identical using `BindingSuperContainer`. [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java:117-130]() |

### Binding from Method Invocation

The `bind()` function is critical for resolving generics during decompilation of method calls. It performs the following:
1. Matches `classSignature.getFormalTypeParameters()` with `boundInstance.getGenericTypes()`.
2. Iterates through method arguments, stripping array dimensions via `getArrayStrippedType()` if necessary.
3. Recursively calls `unboundGeneric.tryFindBinding(bound, res)` to populate the binder.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java:38-98]()

### Merging Binders

The `mergeWith()` method combines two binders. If a type parameter exists in both, it resolves the conflict by checking if one casts to the other or by creating a type clash via `InferredJavaType.mkClash()`.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java:222-261]()

## Special Cases and Edge Cases

### Foreign Unbound Parameters

`hasForeignUnbound()` detects type parameters that come from a different context (e.g., a placeholder from a different class file). This uses `cp.equals(this.cp)` to verify the `ConstantPool` origin.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java:104-114](), [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java:129-138]()

### Interaction with BindingSuperContainer

`BindingSuperContainer` caches relationships between a class and its generic supers. `getBoundAssignable()` uses `GenericTypeBinder.extractBindings()` to reconcile generic parameters when navigating the class hierarchy.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java:42-53](), [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:32]()

### Construction and Anonymous Classes

During the `Op03` phase, `CreationCollector` and `ConstructorInvokationSimple` use generic binding to resolve the types of new objects. `ConstructorInvokationSimple.getFinalDisplayTypeInstance()` strips wildcards from the display type to ensure valid Java syntax (e.g., `new ArrayList<String>()` instead of `new ArrayList<? extends String>()`).

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java:52-58](), [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:133-151]()

### Degenerification

The `getDeGenerifiedType()` method is used throughout the system to obtain the raw type (e.g., `List` from `List<T>`).
- `JavaGenericRefTypeInstance` returns its internal `typeInstance`.
- `JavaGenericPlaceholderTypeInstance` returns the degenerified version of its `bound` (defaulting to `TypeConstants.OBJECT`).
- `JavaWildcardTypeInstance` returns the degenerified version of its `underlyingType`.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java:226-228](), [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java:205-207](), [src/org/benf/cfr/reader/bytecode/analysis/types/JavaWildcardTypeInstance.java:215-217]()

---

# Page: Type Inference and Resolution

# Type Inference and Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/BadBoolAssignmentRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/BadBoolAssignmentRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AnonymousClassConstructorRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AnonymousClassConstructorRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/PrimitiveBoxingRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/PrimitiveBoxingRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/InvalidBooleanCastCleaner.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/InvalidBooleanCastCleaner.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/AbstractFunctionInvokation.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/AbstractFunctionInvokation.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/CastExpression.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/CastExpression.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/MemberFunctionInvokation.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/MemberFunctionInvokation.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/StaticFunctionInvokation.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/StaticFunctionInvokation.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/SuperFunctionInvokation.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/SuperFunctionInvokation.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java](src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/BoundSuperCollector.java](src/org/benf/cfr/reader/bytecode/analysis/types/BoundSuperCollector.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java](src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java)

</details>



## Purpose and Scope

This page documents CFR's type inference and resolution system, which dynamically tracks and resolves types during bytecode analysis. The system handles type conflicts (clashes), maintains delegation chains between related types, and resolves incompatible types to their common supertypes. This is distinct from the static type hierarchy documented in [Type Hierarchy]() and the generic type binding system covered in [Generic Types and Binding]().

## System Overview

CFR's type inference system addresses a fundamental challenge in Java decompilation: bytecode contains limited type information, especially for local variables and intermediate values. The `InferredJavaType` class [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:39-109]() provides a dynamic type tracking mechanism that:

1. Tracks type information across assignments and operations.
2. Detects type conflicts when incompatible types are unified.
3. Resolves conflicts by computing common supertypes.
4. Maintains delegation chains to propagate type refinements.

### Natural Language to Code Entity Space: Type Inference Entry Points

The following diagram maps high-level decompilation events to the specific `InferredJavaType.Source` [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:40-60]() enum constants used to track type origins.

```mermaid
graph TB
    subgraph "Natural Language Concepts"
        Lit["Literal Value"]
        Fld["Class Field"]
        Meth["Method Call"]
        Cons["New Object"]
        Arith["Math/Logic Op"]
        Cast["Type Cast"]
    end
    
    subgraph "InferredJavaType.Source (Code Entities)"
        SourceLiteral["Source.LITERAL"]
        SourceField["Source.FIELD"]
        SourceFunction["Source.FUNCTION"]
        SourceConstructor["Source.CONSTRUCTOR"]
        SourceOperation["Source.OPERATION"]
        SourceTransform["Source.TRANSFORM"]
    end
    
    Lit --- SourceLiteral
    Fld --- SourceField
    Meth --- SourceFunction
    Cons --- SourceConstructor
    Arith --- SourceOperation
    Cast --- SourceTransform
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:39-60]()

## InferredJavaType Architecture

### Core Components

The `InferredJavaType` class uses a delegation-based architecture with three main components [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:71-109]():

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `InferredJavaType` | Public API wrapper | `getJavaTypeInstance()`, `chainFrom()`, `collapseTypeClash()` |
| `IJTInternal` | Internal interface | `getRawType()`, `getJavaTypeInstance()`, `mkDelegate()`, `forceType()` |
| `IJTInternal_Impl` | Single type implementation | Tracks one type with optional delegation |
| `IJTInternal_Clash` | Conflict resolver | Manages multiple incompatible types, resolves to common super |

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:71-123](), [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:441-624]()

### Delegation Chain Pattern

The core innovation of `InferredJavaType` is the delegation chain pattern. When types are unified through assignments (e.g., `a = b`), one type delegates to another rather than copying. This is implemented in `chainFrom()` [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:795-842]().

```mermaid
graph LR
    subgraph "Assignment: a = b"
        A1["a: InferredJavaType<br/>value: IJTInternal_Impl#1"]
        B1["b: InferredJavaType<br/>value: IJTInternal_Impl#2"]
    end
    
    subgraph "Internal State (mkDelegate)"
        Impl1["Impl#1<br/>delegate: IJTInternal_Impl#2"]
        Impl2["Impl#2<br/>type: JavaTypeInstance"]
    end
    
    A1 -.-> Impl1
    B1 -.-> Impl2
    Impl1 -- "delegates to" --> Impl2
```

This design allows type refinements to propagate automatically. When `b`'s type is refined, `a` sees the change without explicit updates.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:795-848](), [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:560-567]()

## Type Clash Detection and Resolution

### IJTInternal_Clash Structure

When incompatible types are unified (e.g., `String` and `Integer`), CFR creates an `IJTInternal_Clash` [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:111-123]().

The clash resolution algorithm in `collapseTypeClash()` [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:204-309]() finds the most specific common supertype:

1. **Collect all supertypes**: For each clashing type, get its `BindingSuperContainer` [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java:10-30]().
2. **Intersection**: Keep only types that appear in ALL clashing types' hierarchies using `getMatches()` [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:133-155]().
3. **Most derived filter**: Use `getMostDerivedType()` [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:421-439]() to remove any type that is a supertype of another type in the match set.
4. **Tiebreaker**: If multiple candidates remain, prefer concrete classes over interfaces.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:111-309](), [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java:60-63]()

## Type Forcing and Locking

### Lock Mechanism

Each `IJTInternal_Impl` has a `locked` boolean that prevents type changes [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:460-465]().

* **Locked**: Types from `FUNCTION` returns, `FIELD` definitions, or `PROTOTYPE` parameters are typically locked.
* **Unlocked**: Types from `LITERAL` or `UNKNOWN` sources are unlocked and can be refined.

The `forceType()` method [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:591-601]() allows explicit type overrides, but respects the lock unless `ignoreLock` is true.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:460-465](), [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:591-601]()

## Constructor Analysis Integration

### CreationCollector and Anonymous Types

The type inference system is critical during `CreationCollector.condenseConstructions()` [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:109-111]().

For anonymous inner classes, the system must infer the base type because the class itself cannot be named in the output. It uses `BindingSuperContainer.getMostLikelyAnonymousType()` [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java:75-92]() to determine the correct superclass or interface to display.

```mermaid
graph TB
    subgraph "CreationCollector (Code Entity)"
        CC["CreationCollector"]
        CC_Collect["collectCreation()"]
        CC_Condense["condenseConstructions()"]
    end
    
    subgraph "Type Resolution Logic"
        IJT_Force["InferredJavaType.forceType()"]
        BSC_Anon["BindingSuperContainer.getMostLikelyAnonymousType()"]
    end
    
    subgraph "Output Expressions"
        CS["ConstructorInvokationSimple"]
        CA["ConstructorInvokationAnonymousInner"]
    end
    
    CC_Collect --> CC_Condense
    CC_Condense --> BSC_Anon
    BSC_Anon --> IJT_Force
    IJT_Force --> CS
    IJT_Force --> CA
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:139-186](), [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java:75-92]()

## Special Type Inference Cases

### Arithmetic and Boolean Logic

The `useInArithOp()` method [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:957-1004]() handles type inference for arithmetic expressions. 

* **Boolean Cleaning**: `InvalidBooleanCastCleaner` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/InvalidBooleanCastCleaner.java:19-31]() and `applyCastTransforms1()` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/InvalidBooleanCastCleaner.java:33-65]() detect when an integral type is being treated as a boolean and insert `!= 0` comparisons where necessary.
* **Boxing/Unboxing**: `PrimitiveBoxingRewriter` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/PrimitiveBoxingRewriter.java:24-35]() uses `InferredJavaType` to decide when to sugar `Integer.valueOf()` or `intValue()` calls.

### Integral Type Chaining

For integral types (byte, short, int, char, boolean), `chainIntegralTypes()` [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:861-889]() uses a priority system. It compares priorities using `compareTypePriorityTo()` [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:1021-1050]() and delegates the lower-priority type to the higher-priority one.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:861-889](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/InvalidBooleanCastCleaner.java:33-65](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/PrimitiveBoxingRewriter.java:87-126]()

---

# Page: Type Usage and Imports

# Type Usage and Imports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AnonymousClassConstructorRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AnonymousClassConstructorRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java](src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/BoundSuperCollector.java](src/org/benf/cfr/reader/bytecode/analysis/types/BoundSuperCollector.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java](src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java](src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumper.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumper.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnnotation.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnnotation.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperRecord.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperRecord.java)
- [src/org/benf/cfr/reader/state/InnerClassTypeUsageInformation.java](src/org/benf/cfr/reader/state/InnerClassTypeUsageInformation.java)
- [src/org/benf/cfr/reader/state/LocalClassAwareTypeUsageInformation.java](src/org/benf/cfr/reader/state/LocalClassAwareTypeUsageInformation.java)
- [src/org/benf/cfr/reader/state/TypeUsageInformation.java](src/org/benf/cfr/reader/state/TypeUsageInformation.java)
- [src/org/benf/cfr/reader/state/TypeUsageInformationEmpty.java](src/org/benf/cfr/reader/state/TypeUsageInformationEmpty.java)
- [src/org/benf/cfr/reader/state/TypeUsageInformationImpl.java](src/org/benf/cfr/reader/state/TypeUsageInformationImpl.java)
- [src/org/benf/cfr/reader/state/TypeUsageUtils.java](src/org/benf/cfr/reader/state/TypeUsageUtils.java)

</details>



## Purpose and Scope

This page documents CFR's type usage tracking and import generation system. During decompilation, CFR must determine which types are referenced by a class and generate appropriate import statements. The `TypeUsageCollector` interface tracks type references throughout analysis, `TypeUsageInformation` aggregates this data for output generation, and `BindingSuperContainer` provides type hierarchy information for resolving references and determining the most specific type names to use.

For information about the type hierarchy itself (e.g., `JavaRefTypeInstance`, generics), see [6.1 Type Hierarchy](). For generic type binding and resolution, see [6.2 Generic Types and Binding](). For type inference during analysis, see [6.3 Type Inference and Resolution]().

---

## Type Usage Collection System

### TypeUsageCollector Interface

The `TypeUsageCollector` interface defines the contract for tracking type references during analysis. All type instances implement a `collectInto(TypeUsageCollector)` method to register themselves.

```mermaid
graph TB
    subgraph "Collection Interface [TypeUsageCollector]"
        TUC["TypeUsageCollector (Interface)"]
        
        collectRefType["collectRefType(JavaRefTypeInstance)"]
        collect["collect(JavaTypeInstance)"]
        collectBulk["collect(Collection&lt;JavaTypeInstance&gt;)"]
        collectFrom["collectFrom(TypeUsageCollectable)"]
        
        TUC --> collectRefType
        TUC --> collect
        TUC --> collectBulk
        TUC --> collectFrom
    end
    
    subgraph "Type Implementations [JavaTypeInstance]"
        JTI["JavaTypeInstance (Interface)"]
        JRTI["JavaRefTypeInstance"]
        JGRTI["JavaGenericRefTypeInstance"]
        JATI["JavaArrayTypeInstance"]
        
        JTI --> |implements| JRTI
        JTI --> |implements| JGRTI
        JTI --> |implements| JATI
    end
    
    subgraph "Collection Pattern"
        collectInto["collectInto(TypeUsageCollector)"]
    end
    
    JTI --> collectInto
    collectInto --> TUC
```

**Sources:**
- [src/org/benf/cfr/reader/state/TypeUsageCollector.java:13-27]()
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:121-127]()

### Collection Implementation Pattern

Every `JavaTypeInstance` registers itself and any component types. Specialized dumpers like `ClassFileDumperEnum` or `ClassFileDumperAnonymousInner` implement `collectTypeUsages` to ensure all nested types are discovered before the final output pass.

| Class | Method | Behavior |
|-------|--------|----------|
| `ClassFileDumperEnum` | `collectTypeUsages(TypeUsageCollector)` | Collects types from enum static variables and constructor invocations. |
| `ClassFileDumperNormal` | `collectTypeUsages(TypeUsageCollector)` | Base implementation for standard classes. |
| `AbstractClassFileDumper` | `dumpImports(Dumper, ClassFile)` | Finalizes the import list by filtering out inner classes and `java.lang` types. |

**Sources:**
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:121-127]()
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java:78-81]()
- [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:111-158]()

---

## Import Generation and Name Shortening

### TypeUsageInformation

`TypeUsageInformation` (and its primary implementation `TypeUsageInformationImpl`) stores the set of used types and determines how they should be rendered. It manages the trade-off between short names and fully qualified names when collisions occur.

```mermaid
graph TB
    subgraph "Name Resolution [TypeUsageInformationImpl]"
        TUI["TypeUsageInformationImpl"]
        displayName["displayName (Map&lt;JavaRefTypeInstance, String&gt;)"]
        shortNames["shortNames (Map&lt;String, LinkedList&lt;JavaRefTypeInstance&gt;&gt;)"]
        
        TUI --> displayName
        TUI --> shortNames
    end
    
    subgraph "Shortening Logic"
        PriClass["PriClass (Priority Ranking)"]
        inner["1. Inner Class of current"]
        package["2. Same Package"]
        other["3. Other"]
        
        PriClass --> inner
        PriClass --> package
        PriClass --> other
    end
```

**Sources:**
- [src/org/benf/cfr/reader/state/TypeUsageInformationImpl.java:22-45]()
- [src/org/benf/cfr/reader/state/TypeUsageInformationImpl.java:108-157]()

### Import Filtering Logic

The `AbstractClassFileDumper` performs the final processing of types into import statements. It applies several rules:
1. **Inner Class Transitivity**: Inner classes are removed, but their transitive outer classes are added to the import set via `InnerClassInfoUtils.getTransitiveOuterClass`. [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:123-132]()
2. **Package Filtering**: Types in the default package (empty package name) are removed. [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:139-144]()
3. **Lang Filtering**: If `HIDE_LANG_IMPORTS` is enabled, `java.lang` types are excluded. [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:150-157]()

---

## BindingSuperContainer and Hierarchy Management

`BindingSuperContainer` manages the superclass and interface hierarchy for a type, including generic bindings.

### Structure and Routes

CFR tracks how a type is related to its ancestors using the `Route` enum:
- `IDENTITY`: The type itself.
- `EXTENSION`: Via class inheritance.
- `INTERFACE`: Via interface implementation.

**Sources:**
- [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java:10-16]()

### Key Functions

| Function | Description |
|----------|-------------|
| `getBoundSuperClasses()` | Returns a map of all ancestors and their generic instantiations. |
| `containsBase(JavaTypeInstance)` | Checks if a type exists in the hierarchy. |
| `getMostLikelyAnonymousType()` | Determines the base type for an anonymous class (usually the first superclass that isn't `Object`, or the first interface). |

**Sources:**
- [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java:55-62]()
- [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java:75-92]()

---

## Type Clash Resolution

During type inference, multiple sources might suggest different types for the same variable. `InferredJavaType` uses `IJTInternal_Clash` to resolve these conflicts by finding common ancestors.

```mermaid
graph TD
    subgraph "Clash Resolution [InferredJavaType]"
        Clash["IJTInternal_Clash"]
        getMatches["getMatches(List&lt;JavaTypeInstance&gt;)"]
        boundSupers["BindingSuperContainer.getBoundSuperClasses()"]
        
        Clash --> getMatches
        getMatches --> boundSupers
    end
    
    subgraph "Resolution Strategy"
        intersect["Retain intersection of keys in boundSuperClasses"]
        collapse["If empty, try collapseTypeClash()"]
    end
    
    boundSupers --> intersect
    intersect --> collapse
```

**Sources:**
- [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:111-124]()
- [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:133-155]()

### Data Flow in CreationCollector

The `CreationCollector` uses `BindingSuperContainer` to handle anonymous inner class constructions, specifically matching arguments passed to the base constructor versus bound variables.

**Sources:**
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:138-156]()

---

# Page: Control Flow Analysis

# Control Flow Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/BytecodeMeta.java](src/org/benf/cfr/reader/bytecode/BytecodeMeta.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecovery.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecovery.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryImpl.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryImpl.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryNone.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryNone.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Cleaner.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Cleaner.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/CompareByIndex.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/CompareByIndex.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Misc.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Misc.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/RemoveDeterministicJumps.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/RemoveDeterministicJumps.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/rewriters/AccountingRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/parse/rewriters/AccountingRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/GotoStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/GotoStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/IfStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/IfStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/WhileStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/WhileStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/BlockType.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/BlockType.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/JumpType.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/JumpType.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/PeerTries.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/PeerTries.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredDo.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredDo.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredFor.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredFor.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredIf.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredIf.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredWhile.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredWhile.java)

</details>



## Purpose and Scope

Control Flow Analysis is responsible for identifying and structuring high-level control flow constructs (loops, switches, conditionals, and try-finally blocks) from the bytecode instruction graph. This analysis occurs primarily during the Op03 stage of the decompilation pipeline, transforming unstructured jump patterns into recognizable Java control flow statements.

For information about the overall transformation pipeline, see [Bytecode Analysis Pipeline](#4). For the Op03 stage specifically, see [Op03: SSA Form and Control Flow](#4.4). For Op04 structured code generation, see [Op04: Structured Code Generation](#4.5).

## System Architecture

Control flow analysis operates in two major phases: **Op03 Pattern Recognition** and **Op04 Block Nesting**. The Op03 phase identifies control flow patterns by analyzing jump patterns in the instruction graph, while Op04 builds the hierarchical nesting structure required for proper Java syntax.

```mermaid
graph TB
    subgraph "Op03 Pattern Recognition Phase"
        Op03List["Op03SimpleStatement List<br/>Linear Statement List"]
        
        subgraph "Block Analysis"
            BuildBlocks["buildBasicBlocks()<br/>Op03Blocks"]
            TopSort["doTopSort()<br/>Topological Ordering"]
        end
        
        subgraph "Pattern Detection"
            BackJumps["Back-Jump Detection<br/>Loop Candidates"]
            FwdJumps["Forward Jump Analysis<br/>Conditional Candidates"]
            MultiTgt["Multi-Target Detection<br/>Switch Candidates"]
        end
        
        subgraph "Rewriters"
            LoopId["LoopIdentifier<br/>identifyLoops1()"]
            SwitchRepl["SwitchReplacer<br/>replaceRawSwitches()"]
            CondRew["ConditionalRewriter<br/>identifyNonjumpingConditionals()"]
            FinalAnal["FinalAnalyzer<br/>identifyFinally()"]
        end
    end
    
    subgraph "Op04 Block Nesting Phase"
        Op04Create["createInitialStructuredBlock()<br/>Op04 Generation"]
        BlockNest["buildNestedBlocks()<br/>Hierarchical Structure"]
    end
    
    subgraph "Helper Systems"
        Block3["Block3<br/>Basic Block Container"]
        PeerTries["PeerTries<br/>Finally-Connected Tries"]
        FinallyGraph["FinallyGraphHelper<br/>Graph Isomorphism"]
        MiscUtils["Misc<br/>followNopGoto, etc."]
    end
    
    Op03List --> BuildBlocks
    BuildBlocks --> TopSort
    TopSort --> BackJumps
    TopSort --> FwdJumps
    TopSort --> MultiTgt
    
    BackJumps --> LoopId
    FwdJumps --> CondRew
    MultiTgt --> SwitchRepl
    TopSort --> FinalAnal
    
    BuildBlocks --> Block3
    FinalAnal --> PeerTries
    FinalAnal --> FinallyGraph
    LoopId --> MiscUtils
    
    LoopId --> Op04Create
    SwitchRepl --> Op04Create
    CondRew --> Op04Create
    FinalAnal --> Op04Create
    
    Op04Create --> BlockNest
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java:32-123](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java:41-82](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:61-98](), [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:37-106]()

## Op03 Phase: Block Building and Topological Sort

### Basic Block Construction

Basic blocks are constructed by grouping maximal sequences of statements where control flow enters at the beginning and exits at the end. CFR uses `Block3` as the intermediate container for these sequences during the Op03 restructuring phase.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java:34-123]()

### Topological Sort with Cycle Handling

The `doTopSort` method orders basic blocks to minimize forward jumps while handling cycles (loops). It uses a "ready set" approach, preferring blocks with zero unprocessed parents. To handle cycles, it can "force" a child to be ready if it belongs to the same `BlockIdentifier` set, effectively identifying the loop entry point.

```mermaid
graph TB
    Input["Input: List&lt;Block3&gt;<br/>Unordered Blocks"]
    
    InitReady["Initialize ready set<br/>Add in.get(0)"]
    
    LoopStart{{"While allBlocks<br/>not empty"}}
    
    CheckReady{"ready.isEmpty()?"}
    
    TakeReady["next = getSingle(ready)"]
    TakeNext["next = getSingle(allBlocks)"]
    
    Process["Process next:<br/>- Add to output<br/>- Remove from allBlocks<br/>- Update children's sources"]
    
    CheckChildren{"For each child:<br/>sources.isEmpty()?"}
    
    AddReady["Add child to ready"]
    
    CheckForce{"Can stay in<br/>fromSet?"}
    
    ForceReady["forceChild.sources.clear()<br/>ready.add(forceChild)"]
    
    Output["Output: Sorted List&lt;Block3&gt;"]
    
    Input --> InitReady
    InitReady --> LoopStart
    LoopStart -->|Yes| CheckReady
    CheckReady -->|No| TakeReady
    CheckReady -->|Yes| TakeNext
    TakeReady --> Process
    TakeNext --> Process
    Process --> CheckChildren
    CheckChildren -->|Yes| AddReady
    CheckChildren -->|No| CheckForce
    AddReady --> CheckForce
    CheckForce -->|Yes| ForceReady
    CheckForce -->|No| LoopStart
    ForceReady --> LoopStart
    LoopStart -->|No| Output
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java:34-123]()

### Block Ordering Heuristics

Heuristics are applied to ensure blocks with no targets appear after their sources, and to handle fall-through targets by potentially inserting `GotoStatement` objects.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java:125-155]()

## Loop Identification

The `LoopIdentifier` class detects loop constructs by identifying back-jumps—jumps where the target index is less than or equal to the source index.

For details, see [Loop Identification](#7.1).

### Back-Jump Detection
CFR filters for statements with back-jumps using `Misc.HasBackJump` and identifies the target of these jumps as potential loop starts. It distinguishes between `WhileStatement` and `DoStatement` (do-while) based on whether the test condition precedes or follows the loop body.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java:41-72](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Misc.java:87-108]()

### Loop Overlap Handling
When loops overlap (e.g., a back-jump from one loop targets the start of another), `fixLoopOverlaps` extends the `BlockIdentifier` scope of the inner loop to encompass the required range, often converting back-jumps into `continue` statements.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java:89-133]()

## Switch Statement Restructuring

`SwitchReplacer` handles the conversion of raw bytecode switch instructions into structured Java `switch` blocks.

For details, see [Switch Statement Restructuring](#7.2).

### Raw Switch Transformation
`RawSwitchStatement` objects are replaced with `SwitchStatement` and associated `CaseStatement` objects. The system then performs contiguity analysis to determine where `break` statements should be inserted and how cases fall through.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:61-98]()

### Duff's Device Handling
CFR includes a specific rewriter for Duff's Device patterns, which are switches that jump into the middle of loops. This is handled by `rewriteDuff`, which produces more legible code than standard duplication techniques.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:107-118]()

## Conditional Statement Rewriting

Conditionals are identified by analyzing `IfStatement` targets and their subsequent convergence points.

For details, see [Conditional Statement Rewriting](#7.3).

### If/Else Detection
The analysis identifies forward jumps and determines if they represent a simple `if` or an `if-else` structure. This involves tracking `BlockIdentifier` boundaries and using `ConditionalUtils` to simplify or negate conditions as needed.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/IfStatement.java:103-125](), [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredIf.java:52-83]()

## Try-Finally Block Analysis

Try-finally blocks are reconstructed by identifying duplicated code patterns at all exit points of a `TryStatement`.

For details, see [Try-Finally Block Analysis](#7.4).

### Finally Block Extraction
`FinalAnalyzer` identifies `TryStatement` instances with `Throwable` handlers. It uses `FinallyGraphHelper` to perform graph isomorphism matching between the code in the catch-all block and code at other exit points (returns, throws, or jumps out of the try).

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:37-79](), [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java:55-112]()

### Peer Try Identification
The `PeerTries` class tracks related try blocks that share the same finally logic, ensuring that nested or sequential tries are correctly associated with a single `finally` block in the structured output.

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:86-106](), [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/PeerTries.java:1-20]()

## Deterministic Jump Removal

As a cleanup pass, `RemoveDeterministicJumps` propagates literal values through the graph to resolve conditional jumps that can be determined at compile-time (e.g., `if (true)`).

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/RemoveDeterministicJumps.java:27-42](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/RemoveDeterministicJumps.java:83-102]()

---

# Page: Loop Identification

# Loop Identification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/BytecodeMeta.java](src/org/benf/cfr/reader/bytecode/BytecodeMeta.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecovery.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecovery.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryImpl.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryImpl.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryNone.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryNone.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Cleaner.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Cleaner.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/CompareByIndex.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/CompareByIndex.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/IterLoopRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/IterLoopRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopLivenessClash.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopLivenessClash.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Misc.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Misc.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/NarrowingTypeRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/NarrowingTypeRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/RemoveDeterministicJumps.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/RemoveDeterministicJumps.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/util/BoxingHelper.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/util/BoxingHelper.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/rewriters/AccountingRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/parse/rewriters/AccountingRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/ForIterStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/ForIterStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/ForStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/ForStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/PeerTries.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/PeerTries.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredDo.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredDo.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredSwitch.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredSwitch.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredWhile.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredWhile.java)

</details>



## Purpose and Scope

Loop identification is a critical component of CFR's control flow analysis system that detects and classifies loop structures in bytecode. This page documents how CFR identifies back-jumps in the control flow graph, classifies loops as `while`, `do-while`, or `for` constructs, and handles complex scenarios such as overlapping loops and pathological cases.

For information about other control flow constructs, see [Switch Statement Restructuring](7.2), [Conditional Statement Rewriting](7.3), and [Try-Finally Block Analysis](7.4). For the broader Op03 transformation pipeline context, see [Op03: SSA Form and Control Flow](4.4).

## Overview

Loop identification operates on the Op03 intermediate representation after SSA form has been assigned. The process analyzes jump patterns in the control flow graph to identify loops, classify their type, and handle edge cases where loops overlap or interact with other control flow structures.

The main entry point is `LoopIdentifier.identifyLoops1()`, which:
1. Identifies back-jumps (jumps to earlier statements).
2. Analyzes each back-jump target as a potential loop start.
3. Classifies loops as `while`, `do-while`, or unconditional loops.
4. Resolves overlapping loop bodies.
5. Inserts appropriate loop statement markers.

**Diagram: Loop Identification Process Flow**

```mermaid
graph TB
    Input["List<Op03SimpleStatement> statements"]
    FindBackJumps["Find Back-Jumps<br/>Misc.HasBackJump"]
    CollectStarts["Collect Unique<br/>Jump Targets"]
    AnalyzeLoop["For Each Start:<br/>Analyze Loop Type"]
    
    WhileCheck["considerAsWhileLoopStart"]
    DoCheck["considerAsDoLoopStart"]
    
    Validate["validateAndAssignLoopIdentifier"]
    InsertMarkers["Insert Loop Statements<br/>WhileStatement/DoStatement"]
    
    FixOverlaps["fixLoopOverlaps<br/>Handle Nested/Overlapping"]
    
    Output["Modified statements<br/>with loop blocks"]
    
    Input --> FindBackJumps
    FindBackJumps --> CollectStarts
    CollectStarts --> AnalyzeLoop
    
    AnalyzeLoop --> WhileCheck
    WhileCheck -->|"Not while"| DoCheck
    WhileCheck -->|"Is while"| Validate
    DoCheck --> Validate
    
    Validate --> InsertMarkers
    InsertMarkers --> FixOverlaps
    FixOverlaps --> Output
```

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java:41-82]()

## Back-Jump Detection

A back-jump is a jump from a later instruction to an earlier one in the instruction sequence. These are the fundamental indicator of loops in bytecode.

### Detection Mechanism

The `Misc.HasBackJump` predicate identifies statements that jump backwards by comparing the `InstrIndex` of the source and target statements.

```mermaid
graph LR
    Statement["Op03SimpleStatement<br/>at index N"]
    Target["Target<br/>at index M"]
    
    Statement -->|"if M <= N"| Target
    
    Check{{"Is Target Index<br/> <= Source Index?"}}
    Statement --> Check
    Check -->|"Yes"| BackJump["Back-Jump<br/>Detected"]
    Check -->|"No"| Forward["Forward Jump"]
```

The implementation checks each statement's targets. Only jumping statements (like `IfStatement` or `GotoStatement`) can create valid back-jumps. Non-jumping statements (like `WhileStatement`) that already represent loops are ignored during initial detection.

**Key Classes:**
- `Misc.HasBackJump`: Predicate to filter statements with back-jumps [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Misc.java:87-108]().
- `Misc.GetBackJump`: Extracts the back-jump target from a statement [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Misc.java:110-122]().
- `InstrIndex`: Provides `isBackJumpTo` and `isBackJumpFrom` methods for index comparison [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Misc.java:60-85]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Misc.java:87-122]()

### Collecting Loop Starts

Once back-jumps are identified, their targets become candidates for loop start positions. Multiple back-jumps may target the same statement (e.g., from `continue` statements or multiple exit conditions), so duplicates are removed using `Functional.uniqAll`.

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java:51-58]()

## Loop Classification

CFR classifies loops into several types based on the structure of the control flow graph.

### While and Do-While Classification

The decompiler attempts to classify each loop as either a `while` loop or a `do-while` loop:

*   **While Loop**: A `while` loop typically starts with a conditional jump (`IfStatement`) that can skip the entire loop body. The `considerAsWhileLoopStart` method validates this pattern [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java:63-65]().
*   **Do-While Loop**: A `do-while` loop executes the body first and tests the condition at the end. The `considerAsDoLoopStart` method identifies these by looking for a back-jump that is itself a conditional [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java:65-66]().

### For-Each (Iter) Loop Sugaring

CFR includes a specialized `IterLoopRewriter` that attempts to sugar standard `for` loops or `while` loops into "enhanced for" (for-each) loops.

**Diagram: Array For-Loop Sugaring**

```mermaid
graph TD
    ForStm["ForStatement<br/>(index-based)"]
    ArrLen["ArrayLength Assignment<br/>bound = arr.length"]
    ArrIdx["ArrayIndex Access<br/>val = arr[index]"]
    
    Match["IterLoopRewriter.rewriteArrayForLoop"]
    
    ForIter["ForIterStatement<br/>for(val : arr)"]
    
    ForStm --> Match
    ArrLen --> Match
    ArrIdx --> Match
    Match --> ForIter
```

The `IterLoopRewriter` uses `WildcardMatch` to identify the pattern where an index variable is incremented and used to access an array or an `Iterator` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/IterLoopRewriter.java:55-103](). If matched, it produces a `ForIterStatement` [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/ForIterStatement.java:15-27]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/IterLoopRewriter.java:55-145](), [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/ForIterStatement.java:15-27]()

## Loop Overlap Handling

A complex scenario occurs when loops overlap or are nested in ways that don't map cleanly to Java's structured control flow.

### The Overlap Problem

Consider a scenario where Loop B starts inside Loop A, but Loop B's back-jump is outside Loop A's perceived end. CFR resolves this in `fixLoopOverlaps`.

**Diagram: Loop Overlap Resolution**

```mermaid
graph LR
    subgraph "Statement Sequence"
        S1["Loop A Start"]
        S2["Loop B Start"]
        S3["Loop A Back-Jump"]
        S4["Loop B Back-Jump"]
    end
    
    S3 -->|"Back to"| S1
    S4 -->|"Back to"| S2
    
    Fix["LoopIdentifier.fixLoopOverlaps"]
    Extend["Extend Loop A to S4"]
    
    S1 --> Fix
    S2 --> Fix
    S3 --> Fix
    S4 --> Fix
    Fix --> Extend
```

The `fixLoopOverlaps` method calculates `requiredExtents`. If a loop start is inside a block that its back-jump is not, that block must be extended to cover the entire loop body [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java:89-133]().

### Rewriting Back-Jumps

When loops overlap, original back-jumps may need to be rewritten into `continue` statements to maintain valid Java structure. The `rewriteEndLoopOverlapStatement` method handles this transformation [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java:181-204]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java:89-204]()

## Loop Statement Insertion

Once identified, loops are marked with specific `Statement` types in the Op03 graph:

| Statement Class | Purpose |
| :--- | :--- |
| `WhileStatement` | Represents a `while(cond)` or `while(true)` loop [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Misc.java:97](). |
| `ForStatement` | Represents a standard `for(init; cond; assign)` loop [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/ForStatement.java:19-31](). |
| `ForIterStatement` | Represents a for-each loop [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/ForIterStatement.java:15-27](). |
| `StructuredWhile` | The Op04 structured representation of a while loop [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredDo.java:61](). |
| `StructuredDo` | The Op04 structured representation of a do-while loop [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredDo.java:12-16](). |

### Pathological Loops

CFR identifies "pathological" loops—loops that consist only of a jump to themselves. These are handled by `considerAsPathologicalLoop`, which ensures they are not optimized away into invalid code [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java:48-49]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java:41-50](), [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredDo.java:59-65]()

## Advanced Transformations

### Duff's Device and Duff Handling

In some cases, bytecode may exhibit patterns similar to "Duff's Device," where switch statements jump into loop bodies. CFR attempts to handle this via `SwitchReplacer.rewriteDuff`. If successful, it adds a `DecompilerComment.DUFF_HANDLING` to the output [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:107-118]().

### Topological Sorting

After loops are identified and block identifiers assigned, `Op03Blocks.doTopSort` is used to order the statements. This method must account for cycles (loops) by prioritizing nodes with zero remaining parents or using heuristics to break cycles when no candidates are ready [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java:34-66]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:107-118](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java:34-123]()

---

# Page: Switch Statement Restructuring

# Switch Statement Restructuring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/BytecodeMeta.java](src/org/benf/cfr/reader/bytecode/BytecodeMeta.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecovery.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecovery.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryImpl.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryImpl.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryNone.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryNone.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Cleaner.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Cleaner.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/CompareByIndex.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/CompareByIndex.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/KotlinSwitchHandler.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/KotlinSwitchHandler.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Misc.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Misc.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/NegativeJumps.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/NegativeJumps.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/RemoveDeterministicJumps.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/RemoveDeterministicJumps.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchEnumRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchEnumRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchPatternRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchPatternRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchStringRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchStringRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/LocalUsageCheck.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/LocalUsageCheck.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/LocalUsageRemover.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/LocalUsageRemover.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/literal/TypedLiteral.java](src/org/benf/cfr/reader/bytecode/analysis/parse/literal/TypedLiteral.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/rewriters/AccountingRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/parse/rewriters/AccountingRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/CaseStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/CaseStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/ConstructorStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/ConstructorStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/ExpressionStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/ExpressionStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/RawSwitchStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/RawSwitchStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/SwitchStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/SwitchStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/PeerTries.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/PeerTries.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredBreak.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredBreak.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredCase.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredCase.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredSwitch.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredSwitch.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/TypeConstants.java](src/org/benf/cfr/reader/bytecode/analysis/types/TypeConstants.java)
- [src/org/benf/cfr/reader/entities/bootstrap/KnownBootstraps.java](src/org/benf/cfr/reader/entities/bootstrap/KnownBootstraps.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/SwitchClassHelper.java](src/org/benf/cfr/reader/entities/classfilehelpers/SwitchClassHelper.java)
- [src/org/benf/cfr/reader/util/ClassFileVersion.java](src/org/benf/cfr/reader/util/ClassFileVersion.java)

</details>



**Purpose**: This document describes how CFR converts raw bytecode switch instructions into structured Java switch/case statements. This process occurs primarily during the Op03 phase of the analysis pipeline and handles complex patterns including non-contiguous cases, back-jumping cases, and "Duff's device" style control flow. It also documents high-level Op04 rewriters for specialized switch types like Enums, Strings, and Pattern Matching.

For loop detection, see [Loop Identification](#7.1). For if/else restructuring, see [Conditional Statement Rewriting](#7.3). For try-finally extraction, see [Try-Finally Block Analysis](#7.4).

## Overview

Switch statement restructuring transforms `RawSwitchStatement` objects (direct bytecode representations) into `SwitchStatement` objects with properly nested `CaseStatement` blocks. The process must handle several challenges:

- **Case contiguity**: Determining which statements belong to which case block.
- **Fall-through detection**: Identifying when one case flows into another.
- **Back-jumping cases**: Cases that jump backward to other cases (often due to compiler optimization or obfuscation).
- **Specialized Switches**: Modern Java features like `String` switches, `Enum` switches, and `Pattern Matching` switches require specific Op04 rewriters.
- **Malformed switches**: Cases with non-linear control flow or "Duff's device" structures.

The transformation occurs in two main phases:
1. **Op03 Phase**: Initial conversion from `RawSwitchStatement` to `SwitchStatement` with `CaseStatement` insertion and contiguity analysis.
2. **Op04 Phase**: High-level desugaring of Enums, Strings, and Patterns using specialized rewriters.

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:61-98](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchEnumRewriter.java:43-60](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchStringRewriter.java:53-75]()

## Switch Statement Representations

```mermaid
graph TB
    subgraph "Op03 Bytecode Level"
        RawSwitch["RawSwitchStatement<br/>switchOn: Expression<br/>switchData: DecodedSwitch"]
        DecodedSwitch["DecodedSwitch<br/>jumpTargets: List&lt;DecodedSwitchEntry&gt;<br/>defaultTarget: InstrIndex"]
        SwitchEntry["DecodedSwitchEntry<br/>value: List&lt;Integer&gt;<br/>bytecodeTarget: InstrIndex"]
    end
    
    subgraph "Op03 Structured Level"
        Switch["SwitchStatement<br/>switchOn: Expression<br/>switchBlock: BlockIdentifier"]
        Case["CaseStatement<br/>values: List&lt;Expression&gt;<br/>caseType: InferredJavaType<br/>switchBlock: BlockIdentifier<br/>caseBlock: BlockIdentifier"]
        SwitchBlock["BlockIdentifier<br/>type: SWITCH"]
        CaseBlock["BlockIdentifier<br/>type: CASE"]
    end
    
    subgraph "Op04 Structured Level"
        StructuredSwitch["StructuredSwitch<br/>switchOn: Expression<br/>body: Op04StructuredStatement"]
        StructuredCase["StructuredCase<br/>values: List&lt;Expression&gt;<br/>body: Op04StructuredStatement"]
    end
    
    RawSwitch -->|replaceRawSwitch| Switch
    Switch --> SwitchBlock
    
    SwitchEntry -->|create for each target| Case
    Case --> CaseBlock
    Case --> SwitchBlock
    
    Switch -->|Op04 Conversion| StructuredSwitch
    Case -->|Op04 Conversion| StructuredCase
```

**Diagram**: Switch statement data structures showing the transformation from raw bytecode to Op04 structured representations.

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:120-267](), [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/RawSwitchStatement.java:24-25](), [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/SwitchStatement.java:26-30](), [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/CaseStatement.java:18-30](), [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredSwitch.java:15-35]()

## Main Processing Pipeline (Op03)

The `SwitchReplacer` handles the fundamental transformation of `TABLESWITCH` and `LOOKUPSWITCH` opcodes.

```mermaid
graph TB
    Start["replaceRawSwitches<br/>SwitchReplacer.java"] --> Filter["Filter for<br/>RawSwitchStatement"]
    Filter --> Loop["For each RawSwitchStatement"]
    
    Loop --> ReplaceRaw["replaceRawSwitch<br/>Convert to SwitchStatement"]
    
    ReplaceRaw --> CheckAllSame{"All targets<br/>same?"}
    CheckAllSame -->|Yes| EmptySwitch["Create empty switch or goto"]
    CheckAllSame -->|No| CreateCases["Create CaseStatement for each target"]
    
    CreateCases --> Sort["Sort statements<br/>by InstrIndex"]
    Sort --> Examine["examineSwitchContiguity<br/>Analyze case blocks"]
    
    Examine --> MoveJumps["moveJumpsToCaseStatements<br/>Redirect jumps"]
    MoveJumps --> Duff["rewriteDuff<br/>Handle Duff's device"]
    
    Duff --> End["Complete Op03 Switch Analysis"]
```

**Diagram**: Main switch restructuring pipeline in Op03.

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:61-118]()

### Contiguity Analysis
The `examineSwitchContiguity` method determines which statements belong to each case block. It uses `Misc.getFarthestReachableInRange` to perform a graph traversal and find the last statement reachable from a case start without leaving the switch's logical range.

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:94-95](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Misc.java:146-179]()

### Duff's Device Handling
CFR detects "Duff's device" (where switch cases interleave with loop boundaries) in `rewriteDuff`. If detected, it adds `DecompilerComment.DUFF_HANDLING` to the output. This allows the decompiler to produce legible code for patterns that would otherwise cause duplication or structural failure.

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:107-118]()

## Specialized Switch Rewriters (Op04)

Once the code is in Op04 (Structured Statement) form, specialized rewriters handle high-level Java features.

### Enum Switch Rewriting
`SwitchEnumRewriter` looks for the pattern where a switch switches on the result of an ordinal lookup in a synthetic array.

- **Pre-Java 21**: Detects `ArrayIndex` on a lookup table (LUT) using `ordinal()`.
- **Java 21+**: Detects direct switches on `ordinal()` as per modern desugaring.
- **Implementation**: Uses `WildcardMatch` to identify the synthetic class and field containing the enum mapping.

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchEnumRewriter.java:58-118]()

### String Switch Rewriting
`SwitchStringRewriter` handles the complex two-stage switch generated by compilers for `String` switches (one switch on `hashCode()`, followed by `equals()` checks, followed by a second switch on a temporary integer).

- **Complex Rewriting**: Collapses the hash-switch and the string-equality checks back into a single `switch(string)`.
- **Empty Switch**: Handles the edge case where a string switch has no content but still performs a `hashCode()` call.

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchStringRewriter.java:65-93]()

### Pattern Matching Switch Rewriting
`SwitchPatternRewriter` processes modern Java switches that use `java.lang.runtime.SwitchBootstraps`.

- **Bootstrap Detection**: Identifies calls to `typeSwitch` or `enumSwitch` bootstrap methods.
- **Pattern Extraction**: Extracts `TypePattern` and `RecordPattern` from the bootstrap arguments and the subsequent guard logic.
- **Handling**: Manages `null` handling cases and `default` branches in pattern switches.

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchPatternRewriter.java:131-160](), [src/org/benf/cfr/reader/bytecode/analysis/types/TypeConstants.java:22-50]()

## Key Classes and Functions

| Entity | Role | Source |
|--------|------|--------|
| `SwitchReplacer` | Core Op03 logic for converting `RawSwitchStatement` to `SwitchStatement`. | [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:60-61]() |
| `replaceRawSwitch` | Main entry point for a single switch transformation. | [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:120-121]() |
| `examineSwitchContiguity` | Determines block boundaries and `BlockIdentifier` assignment. | [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:412-413]() |
| `SwitchEnumRewriter` | Op04 rewriter for Enum switches. | [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchEnumRewriter.java:43-43]() |
| `SwitchStringRewriter` | Op04 rewriter for String switches. | [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchStringRewriter.java:53-53]() |
| `SwitchPatternRewriter` | Op04 rewriter for Pattern Matching switches (Java 17+). | [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchPatternRewriter.java:51-51]() |

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:60-413](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchEnumRewriter.java:43-43](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchStringRewriter.java:53-53](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchPatternRewriter.java:51-51]()

## Duff's Device and Back-Jumping

```mermaid
graph TD
    subgraph "Duff's Device Pattern"
        SwitchDuff["StructuredSwitch"]
        LoopInside["Loop (While/Do)"]
        CaseInside["CaseStatement inside Loop"]
        SwitchDuff --> LoopInside
        LoopInside --> CaseInside
    end

    subgraph "Back-Jump Handling"
        CaseA["Case A (Index 10)"]
        CaseB["Case B (Index 20)"]
        JumpBack["Jump from B to A"]
        CaseB --> JumpBack
        JumpBack --> CaseA
    end

    rewriteDuff["rewriteDuff()<br/>SwitchReplacer.java"]
    buildSwitchCases["buildSwitchCases()<br/>SwitchReplacer.java"]

    SwitchDuff --> rewriteDuff
    JumpBack --> buildSwitchCases
```

**Diagram**: Handling of non-standard control flow in switches.

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:107-118](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:269-353]()

## Configuration Options

Switch restructuring behavior can be tuned via `Options`:

- `ENUM_SWITCH`: Enables/disables enum switch desugaring. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchEnumRewriter.java:60-60]()
- `STRING_SWITCH`: Enables/disables string switch desugaring. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchStringRewriter.java:66-67]()
- `PULL_CODE_CASE`: If enabled, pulls code following the switch into the case blocks if it is only reachable from those cases. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:90-94]()
- `ALLOW_MALFORMED_SWITCH`: Allows the decompiler to proceed even if switch contiguity analysis fails. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:91-94]()

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchEnumRewriter.java:60-60](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchStringRewriter.java:66-67](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java:90-94]()

---

# Page: Conditional Statement Rewriting

# Conditional Statement Rewriting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/Pattern.java](src/org/benf/cfr/reader/bytecode/analysis/parse/Pattern.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/BooleanExpression.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/BooleanExpression.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/BooleanOperation.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/BooleanOperation.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ComparisonOperation.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ComparisonOperation.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConditionalExpression.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConditionalExpression.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/NotOperation.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/NotOperation.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/pattern/RecordPattern.java](src/org/benf/cfr/reader/bytecode/analysis/parse/pattern/RecordPattern.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/pattern/TypePattern.java](src/org/benf/cfr/reader/bytecode/analysis/parse/pattern/TypePattern.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/GotoStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/GotoStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/IfStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/IfStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/WhileStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/WhileStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/BlockIdentifier.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/BlockIdentifier.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/BlockType.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/BlockType.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/ConditionalUtils.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/ConditionalUtils.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/JumpType.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/JumpType.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/expression/StructuredCaseDefinitionExpression.java](src/org/benf/cfr/reader/bytecode/analysis/structured/expression/StructuredCaseDefinitionExpression.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredDo.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredDo.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredFor.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredFor.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredIf.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredIf.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredWhile.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredWhile.java)

</details>



## Purpose and Scope

Conditional Statement Rewriting is an Op03 transformation pass that identifies and restructures unstructured `if` statements in the control flow graph. It converts raw conditional jumps into properly nested `if` and `if-else` blocks by assigning `BlockIdentifier` tags to the underlying statements. This system handles three distinct patterns: trivial if statements, simple if/else statements, and DEX2Jar-specific patterns that arise from Android bytecode decompilation.

For information about loop identification, see [Loop Identification](7.1). For switch statement handling, see [Switch Statement Restructuring](7.2). For try-finally block analysis, see [Try-Finally Block Analysis](7.4).

## System Architecture

The conditional rewriter operates on `Op03SimpleStatement` graphs after exception handling and SSA analysis but before structured code generation (Op04). It transforms forward conditional jumps into structured blocks by analyzing jump targets and intermediate statements.

### Logic to Code Mapping
The following diagram associates the logical transformation steps with the specific classes and methods in the `org.benf.cfr.reader.bytecode.analysis.opgraph.op3rewriters` package.

```mermaid
graph TB
    subgraph "Input: Op03 Graph [Op03SimpleStatement]"
        RawIf["IfStatement<br/>[IfStatement.java]"]
        Target0["Target[0]<br/>(fallthrough)"]
        Target1["Target[1]<br/>(taken branch)"]
    end
    
    subgraph "ConditionalRewriter.java"
        Entry["identifyNonjumpingConditionals()"]
        Filter["IsForwardIf Predicate"]
        
        Trivial["considerAsTrivialIf()"]
        Simple["considerAsSimpleIf()"]
        Dex["considerAsDexIf()"]
    end
    
    subgraph "Resulting Structure [BlockIdentifier.java]"
        IfBlock["SIMPLE_IF_TAKEN<br/>[BlockType.java]"]
        ElseBlock["SIMPLE_IF_ELSE<br/>[BlockType.java]"]
        Marked["Op03SimpleStatement.markBlock()"]
    end
    
    RawIf --> Entry
    Target0 --> Entry
    Target1 --> Entry
    
    Entry --> Filter
    Filter --> Trivial
    Filter --> Simple
    Filter --> Dex
    
    Trivial --> IfBlock
    Simple --> IfBlock
    Simple --> ElseBlock
    Dex --> IfBlock
    
    IfBlock --> Marked
    ElseBlock --> Marked
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java:32-62](), [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/IfStatement.java:17-30](), [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/BlockType.java:9-10]()

## Main Entry Point and Algorithm

The primary entry point `identifyNonjumpingConditionals` performs iterative pattern matching on forward if statements until no more transformations can be applied.

```mermaid
graph TB
    Start["ConditionalRewriter.identifyNonjumpingConditionals()"]
    
    Filter["Functional.filter(statements, new IsForwardIf())"]
    Reverse["Collections.reverse(forwardIfs)"]
    
    TryTrivial{"considerAsTrivialIf()"}
    TrySimple{"considerAsSimpleIf()"}
    TryDex{"considerAsDexIf()"}
    
    Success{"Any pattern matched?"}
    Repeat["Loop while success == true"]
    Done["Exit Loop"]
    
    Start --> Filter
    Filter --> Reverse
    Reverse --> TryTrivial
    
    TryTrivial -->|matched| Success
    TryTrivial -->|no match| TrySimple
    
    TrySimple -->|matched| Success
    TrySimple -->|no match| TryDex
    
    TryDex -->|matched| Success
    TryDex -->|no match| Success
    
    Success -->|yes| Repeat
    Success -->|no| Done
    Repeat --> Filter
```

**Key Parameters:**
- `statements`: List of `Op03SimpleStatement` in the method [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java:46]().
- `blockIdentifierFactory`: Factory for creating new `BlockIdentifier` instances [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java:46]().
- `reduceSimpleScope`: Troolean option `REDUCE_COND_SCOPE` to minimize conditional block scope [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java:49]().

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java:46-62]()

## Forward If Statement Filter

The `IsForwardIf` predicate identifies candidate if statements for rewriting. It ensures that the jump is not a back-jump (which would be a loop) and that the jump type is not already specialized (like a break or continue).

| Check | Requirement | Purpose |
|-------|-------------|---------|
| Statement type | `in.getStatement() instanceof IfStatement` | Must be conditional [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java:38]() |
| Jump type | `ifStatement.getJumpType().isUnknown()` | Not already classified [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java:40]() |
| Direction | `target[1].index > current.index` | Forward jump only [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java:41]() |

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java:35-44]()

## Trivial If Pattern Detection

Trivial if statements are detected when both the taken and not-taken branches immediately jump to the same target. This usually represents an empty if block or artifacting from bytecode generation.

**Detection Logic:**
1. Identify `takenTarget` (index 1) and `notTakenTarget` (index 0) [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java:65-66]().
2. Verify they are adjacent in the statement list [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java:69]().
3. Confirm both are `GotoStatement` instances pointing to the same target [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java:70-73]().
4. Replace the not-taken target with a `CommentStatement("empty if block")` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java:75]().

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java:64-79]()

## Simple If/Else Pattern Detection

This pattern identifies standard `if` and `if-else` blocks. The algorithm determines the scope of the "taken" block and optionally an "else" block.

### Block Identifier Assignment

When a simple if/else is detected, the algorithm assigns `BlockIdentifier` instances to mark statement membership:

| Block Type | Enum Value | Purpose |
|------------|-------------|-------------------|
| `SIMPLE_IF_TAKEN` | `BlockType.SIMPLE_IF_TAKEN` | Marks the body of a standard if [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/BlockType.java:9](). |
| `SIMPLE_IF_ELSE` | `BlockType.SIMPLE_IF_ELSE` | Marks the body of the else branch [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/BlockType.java:10](). |

### Goto Handling
For if-else patterns, the final `GotoStatement` in the "if" block is often transformed. `IfStatement` can be converted to `StructuredIf` which manages the `Op04StructuredStatement` containers for both the if-body and else-body [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/IfStatement.java:103-125]().

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java:319-588](), [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/IfStatement.java:103-125]()

## DEX2Jar Pattern Recognition

DEX2Jar decompilation can produce control flow patterns where an if-block and an else-block are linear but swapped compared to standard Java compiler output. `considerAsDexIf` handles this by reordering the statement list and negating the condition.

### Transformation Logic
1. **Locate Blocks**: Identifies block A (fallthrough) and block B (taken) [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java:115-123]().
2. **Validate Reachability**: Uses `isRangeOnlyReachable` to ensure that block A and block B are self-contained and only reachable via the initial `IfStatement` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java:134-135]().
3. **Rewrite**:
    - Nops out the jump at the end of block A [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java:147]().
    - Swaps the targets of the `IfStatement` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java:151-154]().
    - Negates the condition using `innerIfStatement.setCondition(...)` and `getNegated().simplify()` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java:155]().
    - Re-indexes the statements using `Cleaner.reindexInPlace` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java:162]().

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalRewriter.java:107-165]()

## Expression Rewriting in Conditionals

The `IfStatement` contains a `ConditionalExpression` [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/IfStatement.java:22](). During the rewriting process, several expression-level transformations occur:

| Transformation | Implementation | Description |
|----------------|----------------|-------------|
| **Simplification** | `ConditionalUtils.simplify()` | Reduces boolean expressions (e.g., `!!x` to `x`) [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/IfStatement.java:70](). |
| **Negation** | `condition.getNegated()` | Used when swapping if/else blocks or converting to `while` loops [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/IfStatement.java:74](). |
| **De Morgan's** | `getDemorganApplied()` | Applied during simplification of `BooleanOperation` (AND/OR) [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/BooleanOperation.java:126-128](). |
| **Type Optimization**| `optimiseForType()` | Adjusts comparisons based on inferred types (e.g., boolean vs int) [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/IfStatement.java:145](). |

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/IfStatement.java:69-76](), [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/BooleanOperation.java:126-128](), [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ComparisonOperation.java:152-157]()

## Structured Statement Conversion

Once the Op03 rewriter has identified the blocks, the `IfStatement` is converted into a `StructuredStatement` (Op04) via `getStructuredStatement()` [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/IfStatement.java:103]().

```mermaid
graph LR
    subgraph "Op03 [IfStatement.java]"
        IfOp03["IfStatement"]
        JumpType{"getJumpType()"}
    end

    subgraph "Op04 [StructuredStatement]"
        UnstructuredIf["UnstructuredIf<br/>[UnstructuredIf.java]"]
        StructuredIf["StructuredIf<br/>[StructuredIf.java]"]
        UnstructuredContinue["UnstructuredContinue"]
        UnstructuredBreak["UnstructuredBreak"]
    end

    IfOp03 --> JumpType
    JumpType -->|GOTO| UnstructuredIf
    JumpType -->|CONTINUE| StructuredIf
    JumpType -->|BREAK| StructuredIf
```

- **UnstructuredIf**: Used when the jump is a simple GOTO out of the block [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/IfStatement.java:108]().
- **StructuredIf**: Used for jumps that have been identified as `CONTINUE` or `BREAK` [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/IfStatement.java:110-112]().
- **Anonymous Breaks**: Handles `BREAK_ANONYMOUS` which targets an `AnonBreakTarget` [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/IfStatement.java:113-122]().

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/IfStatement.java:103-125](), [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredIf.java:19-30]()

---

# Page: Try-Finally Block Analysis

# Try-Finally Block Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/BytecodeMeta.java](src/org/benf/cfr/reader/bytecode/BytecodeMeta.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03Blocks.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecovery.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecovery.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryImpl.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryImpl.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryNone.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/TypeHintRecoveryNone.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Cleaner.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Cleaner.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/CompareByIndex.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/CompareByIndex.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/LoopIdentifier.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Misc.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/Misc.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/PushThroughGoto.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/PushThroughGoto.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/RemoveDeterministicJumps.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/RemoveDeterministicJumps.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/SwitchReplacer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/TryRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/TryRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/ResourceReleaseDetector.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/ResourceReleaseDetector.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/MatchOpt.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/MatchOpt.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/TryResourceTransformerFinally.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/TryResourceTransformerFinally.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/TryResourcesCollapser.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/TryResourcesCollapser.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/TryResourcesTransformerBase.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/TryResourcesTransformerBase.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/TryResourcesTransformerJ12.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/TryResourcesTransformerJ12.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/TryResourcesTransformerJ7.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/TryResourcesTransformerJ7.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/TryResourcesTransformerJ9.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/TryResourcesTransformerJ9.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/rewriters/AccountingRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/parse/rewriters/AccountingRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/CatchStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/CatchStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/FinallyStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/FinallyStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/TryStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/TryStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/PeerTries.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/PeerTries.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredCatch.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredCatch.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFinally.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFinally.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredTry.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredTry.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredCatch.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredCatch.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredTry.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredTry.java)

</details>



## Purpose and Scope

This document details CFR's try-finally block analysis system, which identifies and extracts finally blocks from Java bytecode. The Java compiler duplicates finally block code at each exit point of a try block, and this system uses graph isomorphism to detect these duplicates and reconstruct a single finally block.

For loop detection and while/do-while classification, see [7.1 Loop Identification](). For switch statement restructuring, see [7.2 Switch Statement Restructuring](). For conditional if/else detection, see [7.3 Conditional Statement Rewriting]().

## The Finally Block Problem

When Java compiles a try-finally block, it generates duplicated bytecode for the finally block at every possible exit point:

```java
// Source code
try {
    if (condition) return value1;
    doSomething();
    return value2;
} finally {
    cleanup();
}
```

The compiler generates bytecode equivalent to:

```java
// Bytecode structure
try {
    if (condition) {
        cleanup();  // finally copy 1
        return value1;
    }
    doSomething();
    cleanup();  // finally copy 2
    return value2;
} catch (Throwable e) {
    cleanup();  // finally copy 3
    throw e;
}
```

CFR must identify these three copies of `cleanup()` as being the same finally block and extract them into a single finally statement.

Sources: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:1-83]()

## Architecture Overview

```mermaid
graph TB
    subgraph "Input: Op03 Statements with Try Blocks"
        TryStm["TryStatement [parse.statement.TryStatement]<br/>with Throwable handler"]
    end
    
    subgraph "Core Components"
        FinalAnalyzer["FinalAnalyzer [finalhelp.FinalAnalyzer]<br/>identifyFinally()"]
        FinallyCatchBody["FinallyCatchBody [finalhelp.FinallyCatchBody]<br/>Template for matching"]
        FinallyGraphHelper["FinallyGraphHelper [finalhelp.FinallyGraphHelper]<br/>Graph isomorphism matcher"]
        PeerTries["PeerTries [finalhelp.PeerTries]<br/>Related try blocks"]
    end
    
    subgraph "Matching Process"
        ExitPaths["Find exit paths<br/>from try block"]
        Match["Match each exit<br/>against template"]
        Collect["Collect matched<br/>statements"]
    end
    
    subgraph "Extraction"
        Clone["Clone finally body<br/>from template"]
        Relink["Relink control flow<br/>remove duplicates"]
        FinallyStm["FinallyStatement [parse.statement.FinallyStatement]<br/>inserted after catch"]
    end
    
    TryStm --> FinalAnalyzer
    FinalAnalyzer --> FinallyCatchBody
    FinalAnalyzer --> PeerTries
    FinallyCatchBody --> FinallyGraphHelper
    
    FinalAnalyzer --> ExitPaths
    ExitPaths --> Match
    FinallyGraphHelper --> Match
    Match --> Collect
    
    Collect --> Clone
    Clone --> Relink
    Relink --> FinallyStm
```

**Diagram: Try-Finally Analysis Architecture**

The system takes try statements with Throwable handlers and uses graph matching to identify duplicated finally blocks across multiple exit paths. The `FinallyGraphHelper` performs the isomorphism check, while `PeerTries` tracks related try blocks that share the same finally.

Sources: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:32-111](), [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/TryStatement.java:1-20](), [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/FinallyStatement.java:1-20]()

## Key Components

### FinalAnalyzer

The `FinalAnalyzer` class is the main entry point for finally block analysis. It orchestrates the entire detection and extraction process.

**Primary Method**: `identifyFinally(Method, Op03SimpleStatement, List<Op03SimpleStatement>, BlockIdentifierFactory, Set<Op03SimpleStatement>)` [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:37-39]()

| Responsibility | Implementation |
|----------------|----------------|
| **Entry point** | Called once per try block from Op03 rewriting stage |
| **Catch filtering** | Identifies try blocks with Throwable catch handlers |
| **Body construction** | Builds `FinallyCatchBody` from the catch statement |
| **Peer identification** | Discovers related try blocks via `PeerTries` |
| **Extraction** | Clones finally body and removes duplicates |
| **Control flow fixing** | Relinks sources/targets and manages block identifiers |

Key algorithm parameters:
- `possibleFinallyCatch`: The furthest Throwable catch on the chain (heuristic to find the actual finally catch) [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:74]()
- `analysedTries`: Set of already-processed try statements to avoid re-analysis [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:42]()
- `peerTries`: Accumulates related try blocks discovered during analysis [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:86]()

Sources: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:37-111]()

### FinallyCatchBody

Represents the template finally block extracted from the catch statement. This serves as the "canonical" copy against which all exit paths are matched.

```mermaid
graph LR
    PossibleCatch["Op03SimpleStatement [opgraph.Op03SimpleStatement]<br/>CatchStatement with<br/>Throwable handler"]
    
    Build["FinallyCatchBody.build()"]
    
    FinallyCatchBody["FinallyCatchBody [finalhelp.FinallyCatchBody]"]
    
    subgraph "Components"
        CatchStart["catchCodeStart<br/>First statement<br/>in catch block"]
        ThrowOp["throwOp<br/>Final throw/rethrow<br/>statement"]
        Contains["contains()<br/>Set of statements<br/>in finally body"]
    end
    
    PossibleCatch --> Build
    Build --> FinallyCatchBody
    FinallyCatchBody --> CatchStart
    FinallyCatchBody --> ThrowOp
    FinallyCatchBody --> Contains
```

**Diagram: FinallyCatchBody Structure**

The `FinallyCatchBody` is built by walking from the catch statement to identify the contiguous block of code that forms the finally template. The `throwOp` marks where the template ends (the rethrow of the caught exception).

Sources: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:79-84]()

### FinallyGraphHelper

Performs graph isomorphism matching to determine if a given exit path contains a copy of the finally block.

**Core Method**: `match(Op03SimpleStatement test)` [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java:55]()

The matching algorithm uses a work queue with statement pairs `(testStatement, templateStatement)`:

1. Compare statements for equivalence using `Statement.equivalentUnder()` [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java:85]()
2. Track variable assignments to handle SSA renaming via `FinallyEquivalenceConstraint` [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java:69-83]()
3. Process targets recursively, requiring identical control flow structure [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java:123-130]()
4. Handle special case: Java 13+ `addSuppressed` try-catch wrappers [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java:101-112]()
5. Return `Result` containing matched statements or `FAIL` [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java:104-110]()

```mermaid
graph TB
    Start["match(testStart)"]
    
    Queue["Work Queue<br/>Pair&lt;test, template&gt;"]
    
    Compare["equivalentUnder()<br/>with FinallyEquivalenceConstraint"]
    
    Decision{Statements<br/>equivalent?}
    
    TrackVars["Track LValue<br/>assignments for<br/>SSA mapping"]
    
    ProcessTargets["Process targets<br/>recursively"]
    
    Success["Result with<br/>toRemove set"]
    Fail["Result.FAIL"]
    
    Start --> Queue
    Queue --> Compare
    Compare --> Decision
    Decision -->|Yes| TrackVars
    Decision -->|No| Fail
    TrackVars --> ProcessTargets
    ProcessTargets --> Queue
    Queue -->|Empty| Success
```

**Diagram: FinallyGraphHelper Match Algorithm**

The `FinallyEquivalenceConstraint` allows SSA labels and local variables to differ between the test and template, as long as they're consistently renamed. This handles the fact that each duplicated finally block operates on different SSA versions.

Sources: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java:55-172]()

### PeerTries

Manages the set of try statements that are connected by finally blocks. When a try block exits into another try block, both tries share the same finally block.

```mermaid
graph TB
    subgraph "PeerTries Data Structures"
        ToProcess["toProcess [LinkedList]<br/>Work queue of tries"]
        
        SeenEver["seenEver [Set]<br/>Deduplication"]
        
        TriesByLevel["triesByLevel [Map]<br/>Groups by nesting level"]
        
        GuessPeerTryBlocks["guessPeerTryBlocks [Set]<br/>BlockIdentifiers from<br/>catch sources"]
    end
    
    subgraph "Operations"
        Add["add(tryStatement)<br/>Add to work queue<br/>and level group"]
        
        RemoveNext["removeNext()<br/>Pop from work queue"]
        
        GetGroups["getPeerTryGroups()<br/>Return level-organized<br/>peer sets"]
    end
    
    Add --> ToProcess
    Add --> TriesByLevel
    RemoveNext --> ToProcess
    GetGroups --> TriesByLevel
```

**Diagram: PeerTries Data Structure**

The `CompositeBlockIdentifierKey` groups try statements by their block identifier sets, ensuring that nested tries are processed in the correct order. The `guessPeerTryBlocks` provides a hint from the catch block's sources about which tries might be related.

Sources: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/PeerTries.java:44-120]()

## Analysis Algorithm

The finally block analysis follows a multi-phase algorithm:

```mermaid
graph TB
    Phase1["Phase 1: Initial Detection<br/>Find try with Throwable handler"]
    Phase2["Phase 2: Body Construction<br/>Build FinallyCatchBody template"]
    Phase3["Phase 3: Peer Discovery<br/>Initialize PeerTries"]
    Phase4["Phase 4: Exit Matching<br/>Match each try's exits"]
    Phase5["Phase 5: Validation<br/>Require 2+ matches"]
    Phase6["Phase 6: Extraction<br/>Clone finally body"]
    Phase7["Phase 7: Rewiring<br/>Remove duplicates,<br/>fix control flow"]
    
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Phase4
    Phase4 -->|Loop until<br/>no more peers| Phase4
    Phase4 --> Phase5
    Phase5 -->|Valid| Phase6
    Phase5 -->|Invalid| Abort["Abort: Not a finally"]
    Phase6 --> Phase7
```

**Diagram: Finally Analysis Algorithm Phases**

Sources: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:37-111]()

### Phase 1-3: Detection and Setup

The analysis begins by filtering try statements for those with Throwable catch handlers [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:49-65]():

```java
// From identifyFinally()
List<Op03SimpleStatement> catchStarts = Functional.filter(targets, 
    new TypeFilter<CatchStatement>(CatchStatement.class));
    
for (Op03SimpleStatement catchS : catchStarts) {
    CatchStatement catchStatement = (CatchStatement) catchS.getStatement();
    List<ExceptionGroup.Entry> exceptions = catchStatement.getExceptions();
    for (ExceptionGroup.Entry exception : exceptions) {
        if (exception.getExceptionGroup().getTryBlockIdentifier() == tryBlockIdentifier) {
            JavaRefTypeInstance catchType = exception.getCatchType();
            if (TypeConstants.throwableName.equals(catchType.getRawName())) {
                possibleCatches.add(catchS);
            }
        }
    }
}
```

The heuristic assumes the "furthest" Throwable catch on the chain is the actual finally catch [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:74](). Then `FinallyCatchBody.build()` constructs the template from this catch statement [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:79]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:44-86]()

### Phase 4: Exit Path Matching

For each try in the peer set, the algorithm identifies all exit paths and matches them against the finally template [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:667-684]():

```java
// From identifyFinally2()
GraphVisitor<Op03SimpleStatement> gv = new GraphVisitorDFS<Op03SimpleStatement>(
    in.getTargets().get(0), 
    new BinaryProcedure<Op03SimpleStatement, GraphVisitor<Op03SimpleStatement>>() {
        @Override
        public void call(Op03SimpleStatement arg1, GraphVisitor<Op03SimpleStatement> arg2) {
            if (arg1.getBlockIdentifiers().contains(tryBlockIdentifier)) {
                if (arg1.isPossibleExitFor(tryBlockIdentifier)) {
                    if (attemptCopy == 1) exitPaths.add(arg1);
                }
                arg2.enqueue(arg1.getTargets());
            } else {
                exitPaths.add(arg1);
            }
        }
    });
```

The graph visitor walks from the try block's first statement, staying within the try block, and collects all statements that either exit the block or are outside it. These become exit points to test. Each exit path is then matched using `finallyGraphHelper.match(legitExitStart)` [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:689]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:667-760]()

## Graph Isomorphism Matching

The `FinallyGraphHelper.match()` method is the core of finally detection. It performs structural comparison between the test path and the template.

### Equivalence Constraint

The matching uses a custom `FinallyEquivalenceConstraint` that allows SSA variables to differ [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java:69]():

```mermaid
graph TB
    subgraph "FinallyEquivalenceConstraint [finalhelp.FinallyEquivalenceConstraint]"
        Maps["SSA Mapping Tables"]
        
        SSAMap["rhsToLhsMap [Map]<br/>Map&lt;StackSSALabel, StackSSALabel&gt;"]
        LocalMap["rhsToLhsLVMap [Map]<br/>Map&lt;LocalVariable, LocalVariable&gt;"]
        ValidSSA["validSSA [Set]<br/>Assigned in finally"]
        ValidLocal["validLocal [Set]<br/>Assigned in finally"]
        
        Maps --> SSAMap
        Maps --> LocalMap
        Maps --> ValidSSA
        Maps --> ValidLocal
    end
    
    subgraph "Equivalence Check"
        Compare["equivalent(o1, o2)"]
        
        CheckSSA{o1, o2 are<br/>StackSSALabel?}
        CheckLocal{o1, o2 are<br/>LocalVariable?}
        
        MapSSA["Map o2 → o1<br/>if o1 in validSSA"]
        MapLocal["Map o2 → o1<br/>if o1 in validLocal"]
        
        DefaultEq["Default equivalence<br/>check"]
        
        Compare --> CheckSSA
        CheckSSA -->|Yes| MapSSA
        CheckSSA -->|No| CheckLocal
        CheckLocal -->|Yes| MapLocal
        CheckLocal -->|No| DefaultEq
        
        MapSSA --> DefaultEq
        MapLocal --> DefaultEq
    end
```

**Diagram: FinallyEquivalenceConstraint Logic**

The constraint tracks which SSA labels and local variables have been assigned within the finally block. For these variables, it allows the template and test to use different versions, as long as they're used consistently.

Sources: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java:191-260]()

### Java 13+ Try-with-Resources Handling

Java 13 introduced a special pattern for try-with-resources that wraps finally blocks with an additional try-catch for `addSuppressed` calls. The matcher detects this pattern via `treatAsJava13Finally` [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java:174]() and skips the try-catch wrapper [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java:101-112]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinallyGraphHelper.java:174-189]()

## Peer Try Identification

Multiple try blocks can share a finally block when the try block exits jump into each other. The `PeerTries` class identifies these relationships [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/PeerTries.java:44]().

### Discovery Process

```mermaid
graph TB
    Start["Start with initial try"]
    
    FindExits["Find exit paths<br/>from try block"]
    
    CheckExit{Exit jumps<br/>into another<br/>try block?}
    
    AddPeer["Add target try<br/>to PeerTries"]
    
    NextTry["Process next<br/>try from queue"]
    
    Done["All peers found"]
    
    Start --> FindExits
    FindExits --> CheckExit
    CheckExit -->|Yes| AddPeer
    CheckExit -->|No| NextTry
    AddPeer --> NextTry
    NextTry -->|More peers| FindExits
    NextTry -->|Empty| Done
```

**Diagram: Peer Try Discovery Algorithm**

The algorithm uses `addPeerTries()` to scan exit paths for jumps into other try blocks [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:745-751]():

```java
private static void addPeerTries(Set<Op03SimpleStatement> exitPaths, PeerTries peerTries) {
    for (Op03SimpleStatement exit : exitPaths) {
        if (exit.getStatement() instanceof TryStatement) {
            peerTries.add(exit);
        }
    }
}
```

Sources: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:700-760]()

## Finally Block Extraction

Once all exit paths have been matched and validated, the finally block is extracted.

### Clone and Insert

The extraction process clones the template finally body and inserts it after the last catch block [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:292-300]().

```mermaid
graph TB
    subgraph "Original Structure"
        OrigTry["try { ... }"]
        LastCatch["catch (Throwable e) {<br/>  cleanup(); // template<br/>  throw e;<br/>}"]
    end
    
    subgraph "Extraction Process"
        FindLast["Find last statement<br/>in last catch block"]
        
        CreateFinally["Create FinallyStatement [parse.statement.FinallyStatement]<br/>with new BlockIdentifier"]
        
        CloneBody["Clone each statement<br/>from template"]
        
        UpdateBlocks["Update block identifiers:<br/>- Remove old blocks<br/>- Add finally block<br/>- Add containing blocks"]
        
        LinkGraph["Link control flow:<br/>- FinallyStatement → first<br/>- Internal links<br/>- EndRewrite for exits"]
    end
    
    subgraph "Result Structure"
        NewTry["try { ... }"]
        NewCatch["catch (...) { ... }"]
        NewFinally["finally {<br/>  cleanup();<br/>}"]
    end
    
    OrigTry --> FindLast
    LastCatch --> FindLast
    FindLast --> CreateFinally
    CreateFinally --> CloneBody
    CloneBody --> UpdateBlocks
    UpdateBlocks --> LinkGraph
    
    LinkGraph --> NewTry
    LinkGraph --> NewCatch
    LinkGraph --> NewFinally
```

**Diagram: Finally Block Extraction Process**

The cloning process preserves statement structure but updates metadata [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:362-385]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:292-396]()

## Control Flow Rewiring

After extraction, duplicated finally blocks are removed and control flow is fixed.

### Duplicate Removal

For each matched exit path, the system redirects sources to the post-finally destination and nops out the duplicated statements [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:408-412]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:408-534]()

### Source Rewiring Cases

Different statement types require different rewiring strategies. For example, `IfStatement` requires an intermediate `Nop` because an if statement's taken target must be a valid jump destination [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:413-426]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:413-486]()

### Peer Try Unlinking

Peer tries (except the original) are unlinked from their catch handlers and merged into the original try, then the peer try statements are nopped out [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:148-164]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/finalhelp/FinalAnalyzer.java:148-273]()

## Structured Representation

After Op03 processing, the finally block is represented in Op04 as a `StructuredTry` containing a `finallyBlock` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredTry.java:22]().

```java
// From StructuredTry.java
public void setFinally(Op04StructuredStatement finallyBlock) {
    this.finallyBlock = finallyBlock;
}
```

The `StructuredTry.dump()` method handles the final code generation, ensuring the `finally` keyword and its block are printed correctly [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredTry.java:84-87]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredTry.java:1-115](), [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredCatch.java:1-39]()

---

# Page: Expression System

# Expression System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/BadCompareRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/BadCompareRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/Expression.java](src/org/benf/cfr/reader/bytecode/analysis/parse/Expression.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/LValue.java](src/org/benf/cfr/reader/bytecode/analysis/parse/LValue.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/Statement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/Statement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/AbstractExpression.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/AbstractExpression.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/AssignmentExpression.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/AssignmentExpression.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/TernaryExpression.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/TernaryExpression.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/AbstractLValue.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/AbstractLValue.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/ArrayVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/ArrayVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StackSSALabel.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StackSSALabel.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/AbstractStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/AbstractStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/AssignmentPreMutation.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/AssignmentPreMutation.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/AssignmentSimple.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/AssignmentSimple.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/CompoundStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/CompoundStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java](src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java)
- [src/org/benf/cfr/reader/bytecode/analysis/variables/Ident.java](src/org/benf/cfr/reader/bytecode/analysis/variables/Ident.java)
- [src/org/benf/cfr/reader/bytecode/analysis/variables/VariableFactory.java](src/org/benf/cfr/reader/bytecode/analysis/variables/VariableFactory.java)

</details>



## Purpose and Scope

This document describes CFR's expression representation system, which models all Java expressions encountered during decompilation. The expression system includes LValues (assignable locations like variables and fields), literals, type casting, constructor invocations, and a pattern matching framework for expression rewriting and transformation.

For information about how expressions flow through the decompilation pipeline, see [Bytecode Analysis Pipeline](#4). For details on type inference and resolution, see [Type System](#6). For structured statement representation that contains these expressions, see [Structured Statement System](#11).

## Expression Representation Overview

CFR represents expressions through a hierarchy of classes implementing the `Expression` interface. Each expression carries type information through `InferredJavaType` and supports various transformation operations including cloning, rewriting, and precedence-based dumping.

### Core Expression Abstractions

```mermaid
graph TB
    subgraph "Expression Core"
        Expression["Expression Interface<br/>bytecode/analysis/parse/Expression"]
        AbstractExpression["AbstractExpression<br/>Base Implementation"]
        LValue["LValue Interface<br/>Assignable Locations"]
        AbstractLValue["AbstractLValue<br/>Base LValue"]
    end
    
    subgraph "Expression Categories"
        Literal["Literal<br/>Constants"]
        TypedLiteral["TypedLiteral<br/>Typed Constants"]
        Cast["CastExpression<br/>Type Casts"]
        Arithmetic["ArithmeticOperation<br/>Binary Ops"]
        Function["Function Invocations<br/>Member/Static/Super"]
        Constructor["Constructor Invocations<br/>Simple/Anonymous"]
        Ternary["TernaryExpression<br/>Conditional ?:"]
    end
    
    subgraph "LValue Implementations"
        LocalVar["LocalVariable<br/>Method Parameters/Locals"]
        FieldVar["FieldVariable<br/>Instance Fields"]
        StaticVar["StaticVariable<br/>Static Fields"]
        StackLabel["StackSSALabel<br/>SSA Stack Values"]
        ArrayVar["ArrayVariable<br/>Array Elements"]
    end
    
    Expression --> AbstractExpression
    AbstractExpression --> Literal
    AbstractExpression --> Cast
    AbstractExpression --> Arithmetic
    AbstractExpression --> Function
    AbstractExpression --> Constructor
    AbstractExpression --> Ternary
    
    Expression --> LValue
    LValue --> AbstractLValue
    AbstractLValue --> LocalVar
    AbstractLValue --> FieldVar
    AbstractLValue --> StaticVar
    AbstractLValue --> StackLabel
    AbstractLValue --> ArrayVar
    
    Literal -.contains.-> TypedLiteral
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/Expression.java:1-50](), [src/org/benf/cfr/reader/bytecode/analysis/parse/LValue.java:1-70](), [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/AbstractExpression.java:21-147](), [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/AbstractLValue.java:1-50]()

### Expression Capabilities

All expressions in CFR support a standardized set of operations defined in the `Expression` interface:

| Operation | Purpose | Return Type |
|-----------|---------|-------------|
| `getInferredJavaType()` | Get type information | `InferredJavaType` |
| `dump(Dumper)` | Generate Java source code | `Dumper` |
| `deepClone(CloneHelper)` | Create independent copy | `Expression` |
| `replaceSingleUsageLValues(...)` | Inline single-use variables | `Expression` |
| `applyExpressionRewriter(...)` | Apply transformation pass | `Expression` |
| `collectTypeUsages(...)` | Track type references | `void` |
| `collectUsedLValues(...)` | Track variable usage | `void` |
| `getPrecedence()` | Get operator precedence | `Precedence` |
| `canThrow(ExceptionCheck)` | Check if can throw exception | `boolean` |

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/Expression.java:1-50](), [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/AbstractExpression.java:31-110]()

## LValues: Assignable Locations

LValues represent locations that can be assigned to in Java code. CFR models five distinct categories of LValues, each with specialized behavior.

### LValue Interface Contract

```mermaid
graph LR
    subgraph "LValue Contract"
        LValue["LValue Interface"]
        
        Ops["Core Operations"]
        Assignment["Assignment Tracking"]
        SSA["SSA Support"]
        Mutation["Mutation Analysis"]
    end
    
    LValue --> Ops
    LValue --> Assignment
    LValue --> SSA
    LValue --> Mutation
    
    Ops --> |"getNumberOfCreators()"| CreatorCount["Track Definition Count"]
    Assignment --> |"collectLValueAssignments(...)"| Collector["Collect All Assignments"]
    SSA --> |"collectVariableMutation(...)"| SSAIds["Generate SSA Identifiers"]
    Mutation --> |"replaceSingleUsageLValues(...)"| Inline["Enable Inlining"]
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/LValue.java:15-69]()

### LValue Implementation Types

| LValue Type | Class | Purpose | Characteristics |
|-------------|-------|---------|-----------------|
| **Local Variable** | `LocalVariable` | Method parameters and local variables | Has `NamedVariable`, stack index, `Ident` [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java:21-40]() |
| **Field Variable** | `FieldVariable` | Instance field access (object.field) | Contains object expression, field metadata [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java:26-38]() |
| **Static Variable** | `StaticVariable` | Static field access (Class.field) | Class-qualified, supports simple/FQN forms [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java:19-57]() |
| **Stack SSA Label** | `StackSSALabel` | SSA form stack values | Unique ID, tracks source/usage count [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StackSSALabel.java:16-25]() |
| **Array Variable** | `ArrayVariable` | Array element access (array[index]) | Wraps `ArrayIndex` expression [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/ArrayVariable.java:15-30]() |

For detailed information about each LValue type, see [LValues and Variables](#8.1).

## Typed Literals

CFR represents constant values through the `TypedLiteral` class, which combines a literal value with its inferred Java type. This enables proper rendering of numeric literals (hex vs decimal), character literals, and special handling for boolean values.

### Literal Rendering Strategy

CFR uses context-aware rendering for literals based on type and value:

- **Integers**: Rendered as decimal, hex (0x...), boolean (true/false), or char ('x').
- **Boolean Inference**: Integer 0/1 literals initially guessed as boolean, promoted to int if used in arithmetic.
- **Boolean Edge Case**: Non-0/1 values render as "X != 0" to preserve abnormal values.

For details on literal construction and type casting, see [Literals and Type Casting](#8.2).

## Cast Expressions

The `CastExpression` class represents explicit type casts in Java code. CFR distinguishes between implicit casts (which can be omitted) and forced casts (which must be rendered).

### Cast Expression Lifecycle

Cast expressions undergo transformation through multiple pipeline stages:

1. **Creation**: Casts created for all type conversions, including implicit ones.
2. **Boxing Rewriting**: `PrimitiveBoxingRewriter` removes redundant casts during boxing/unboxing [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/PrimitiveBoxingRewriter.java:156-203]().
3. **Implicit Removal**: Casts that can be inferred from context are stripped.
4. **Forced Preservation**: Casts marked as `forced` are always rendered.

For details on cast handling, see [Literals and Type Casting](#8.2).

## Boxing and Unboxing

CFR handles primitive boxing (int → Integer) and unboxing (Integer → int) through the `PrimitiveBoxingRewriter`, which operates during the Op04 stage to "sugar" boxing operations into implicit conversions.

### Boxing/Unboxing Recognition

```mermaid
graph TB
    subgraph "Boxing Pattern Recognition"
        PBR["PrimitiveBoxingRewriter<br/>op4rewriters/PrimitiveBoxingRewriter"]
        
        Boxing["Boxing Detection<br/>Integer.valueOf(int)"]
        Unboxing["Unboxing Detection<br/>intValue()"]
    end
    
    subgraph "Context-Aware Removal"
        Param["sugarParameterBoxing()<br/>Function Arguments"]
        NonParam["sugarNonParameterBoxing()<br/>Other Contexts"]
    end
    
    PBR --> Boxing
    PBR --> Unboxing
    
    Boxing --> Param
    Unboxing --> NonParam
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/PrimitiveBoxingRewriter.java:1-120]()

## Pattern Matching System

CFR uses a sophisticated wildcard-based pattern matching system for expression rewriting. The `WildcardMatch` class acts as a factory and state container for wildcard patterns that can match and capture expressions, LValues, and other code constructs.

### Wildcard Architecture

```mermaid
graph TB
    subgraph "WildcardMatch Factory"
        WM["WildcardMatch<br/>parse/wildcard/WildcardMatch"]
        
        State["Captured State<br/>Maps: name → matched value"]
    end
    
    subgraph "Wildcard Types"
        Expr["ExpressionWildcard"]
        LVal["LValueWildcard"]
        Stack["StackLabelWildcard"]
        MemberFn["MemberFunctionInvokationWildcard"]
        StaticFn["StaticFunctionInvokationWildcard"]
        Ctor["ConstructorInvokationSimpleWildcard"]
    end
    
    WM --> State
    WM -.creates.-> Expr
    WM -.creates.-> LVal
    WM -.creates.-> Stack
    WM -.creates.-> MemberFn
    WM -.creates.-> StaticFn
    WM -.creates.-> Ctor
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:37-150]()

### Wildcard Pattern Matching Lifecycle

Each wildcard type implements matching logic where:

1. **First Match**: Wildcard captures the value and returns true.
2. **Subsequent Matches**: Wildcard compares against captured value.
3. **Reset**: `WildcardMatch.reset()` clears all captured values for reuse [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:65-82]().

For detailed information about the pattern matching system, see [Pattern Matching System](#8.4).

## Related Systems

- **Type System** ([Type System](#6)): Provides `InferredJavaType` and `JavaTypeInstance` used by all expressions.
- **Bytecode Analysis Pipeline** ([Bytecode Analysis Pipeline](#4)): Expressions are created and transformed through Op01-Op04 stages.
- **Structured Statement System** ([Structured Statement System](#11)): Expressions are embedded in structured statements like `StructuredAssignment` [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/AssignmentSimple.java:27]().
- **Constructor Invocations** ([Constructor Invocations](#8.3)): Specialized handling for object creation and anonymous inner classes via `CreationCollector` [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/AssignmentSimple.java:75-77]().

---

# Page: LValues and Variables

# LValues and Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/BadCompareRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/BadCompareRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/LValue.java](src/org/benf/cfr/reader/bytecode/analysis/parse/LValue.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/AbstractFieldVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/AbstractFieldVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/AbstractLValue.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/AbstractLValue.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/ArrayVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/ArrayVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StackSSALabel.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StackSSALabel.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java](src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java)
- [src/org/benf/cfr/reader/bytecode/analysis/variables/Ident.java](src/org/benf/cfr/reader/bytecode/analysis/variables/Ident.java)
- [src/org/benf/cfr/reader/bytecode/analysis/variables/VariableFactory.java](src/org/benf/cfr/reader/bytecode/analysis/variables/VariableFactory.java)
- [src/org/benf/cfr/reader/bytecode/analysis/variables/VariableNamer.java](src/org/benf/cfr/reader/bytecode/analysis/variables/VariableNamer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/variables/VariableNamerDefault.java](src/org/benf/cfr/reader/bytecode/analysis/variables/VariableNamerDefault.java)
- [src/org/benf/cfr/reader/bytecode/analysis/variables/VariableNamerHinted.java](src/org/benf/cfr/reader/bytecode/analysis/variables/VariableNamerHinted.java)
- [src/org/benf/cfr/reader/entities/attributes/LocalVariableEntry.java](src/org/benf/cfr/reader/entities/attributes/LocalVariableEntry.java)

</details>



## Purpose and Scope

This document describes the LValue system in CFR, which represents assignable locations in Java code. LValues (Left-hand Values) are entities that can appear on the left side of an assignment and include local variables, field accesses, static fields, array elements, and intermediate SSA labels.

This page focuses on the LValue abstraction and its concrete implementations. For information about expressions that produce values (right-hand side), see [8.2 Literals and Type Casting](). For information about how LValues are scoped and declared in structured code, see [11.3 Variable Scope Discovery]().

## The LValue Interface

The `LValue` interface defines the contract for all assignable locations in the decompiled code. It serves as a fundamental abstraction throughout the analysis pipeline, particularly during SSA analysis (Op03) and structured code generation (Op04).

### Core Responsibilities

```mermaid
graph TB
    LValue["LValue Interface<br/>org.benf.cfr.reader.bytecode.analysis.parse.LValue"]
    
    subgraph "Type Information"
        Type["getInferredJavaType()<br/>Type tracking during analysis"]
        Annotated["getAnnotatedCreationType()<br/>Annotations on declarations"]
    end
    
    subgraph "SSA Analysis"
        Creators["getNumberOfCreators()<br/>Assignment count"]
        Mutation["collectVariableMutation()<br/>SSA identifier creation"]
        Assignments["collectLValueAssignments()<br/>Track where assigned"]
    end
    
    subgraph "Code Transformation"
        Replace["replaceSingleUsageLValues()<br/>Inline single-use variables"]
        Rewrite["applyExpressionRewriter()<br/>Apply transformations"]
        Blacklist["doesBlackListLValueReplacement()<br/>Prevent invalid replacements"]
    end
    
    subgraph "Usage Tracking"
        Usage["collectLValueUsage()<br/>Where used"]
        TypeUsage["collectTypeUsages()<br/>Types referenced"]
    end
    
    subgraph "Output Generation"
        Dump["dump(Dumper, boolean)<br/>Generate Java code"]
        Final["markFinal/isFinal()<br/>Final modifier"]
        Var["markVar/isVar()<br/>Var keyword (Java 10+)"]
        Iterator["validIterator()<br/>Enhanced for-loop eligibility"]
    end
    
    LValue --> Type
    LValue --> Annotated
    LValue --> Creators
    LValue --> Mutation
    LValue --> Assignments
    LValue --> Replace
    LValue --> Rewrite
    LValue --> Blacklist
    LValue --> Usage
    LValue --> TypeUsage
    LValue --> Dump
    LValue --> Final
    LValue --> Var
    LValue --> Iterator
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/LValue.java:1-70]()

### Key Methods

| Method | Purpose | Usage Context |
|--------|---------|---------------|
| `getInferredJavaType()` | Returns the inferred type of this LValue | Type inference, casting decisions |
| `getNumberOfCreators()` | Number of assignments to this LValue | SSA analysis, single-use optimization |
| `collectVariableMutation()` | Creates SSA identifiers for this variable | Op03 SSA transformation |
| `replaceSingleUsageLValues()` | Replace single-use LValues with their values | Expression simplification |
| `applyExpressionRewriter()` | Apply transformation rules | Pattern matching, optimization |
| `markFinal()` / `isFinal()` | Manage final modifier | Effectively final analysis |
| `markVar()` / `isVar()` | Use `var` keyword (Java 10+) | Type inference display |
| `validIterator()` | Can be used in enhanced for-loop | For-each loop detection |
| `dump(Dumper, boolean)` | Generate Java source code | Output generation (Op04) |

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/LValue.java:1-70]()

## LValue Type Hierarchy

CFR implements five primary types of LValues, each representing different kinds of assignable locations in Java bytecode:

```mermaid
graph TB
    LValue["«interface»<br/>LValue"]
    Abstract["AbstractLValue<br/>Base implementation"]
    
    LocalVar["LocalVariable<br/>Local variables & parameters"]
    FieldVar["FieldVariable<br/>Instance field access"]
    StaticVar["StaticVariable<br/>Static field access"]
    StackSSA["StackSSALabel<br/>SSA stack entries (intermediate)"]
    ArrayVar["ArrayVariable<br/>Array element access"]
    
    AbstractField["AbstractFieldVariable<br/>Shared field logic"]
    
    LValue --> Abstract
    Abstract --> LocalVar
    Abstract --> StackSSA
    Abstract --> ArrayVar
    Abstract --> AbstractField
    
    AbstractField --> FieldVar
    AbstractField --> StaticVar
```

**Sources:** 
- [src/org/benf/cfr/reader/bytecode/analysis/parse/LValue.java:1-70]()
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/AbstractLValue.java:1-106]()

## LValue Implementations

### LocalVariable

`LocalVariable` represents local variables and method parameters. Each local variable is uniquely identified by its stack position, bytecode offset, and an `Ident` object.

#### Structure

```mermaid
graph LR
    LocalVar["LocalVariable"]
    Name["NamedVariable<br/>Display name"]
    Idx["int idx<br/>Stack position"]
    Ident["Ident<br/>Unique identifier"]
    Offset["int originalRawOffset<br/>Bytecode offset"]
    Type["InferredJavaType<br/>Type information"]
    
    Flags["Flags:<br/>• guessedFinal<br/>• guessedVar<br/>• ignored"]
    Annot["JavaAnnotatedTypeInstance<br/>customCreationType"]
    
    LocalVar --> Name
    LocalVar --> Idx
    LocalVar --> Ident
    LocalVar --> Offset
    LocalVar --> Type
    LocalVar --> Flags
    LocalVar --> Annot
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java:21-186]()

#### Key Features

- **Naming**: Uses `VariableNamer` to generate human-readable names from bytecode slots [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java:34-35]().
- **Final Analysis**: Tracks whether variable is effectively final for lambda/inner class capture [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java:62-69]().
- **Var Keyword**: Can be marked to use `var` instead of explicit type (Java 10+) [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java:72-86]().
- **Ignored Variables**: Can be marked as ignored (e.g., unused parameters or synthetic placeholders) [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java:76-81]().
- **SSA Support**: Creates SSA identifiers for mutation tracking [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java:149-151]().

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java:1-186]()

### FieldVariable

`FieldVariable` represents instance field access on an object. The object expression is stored and used to determine whether to print qualified access.

#### Structure

```mermaid
graph LR
    FieldVar["FieldVariable"]
    Object["Expression object<br/>Object being accessed"]
    Field["ClassFileField<br/>Field metadata"]
    Owner["JavaTypeInstance<br/>Owning class"]
    Name["String fieldName"]
    
    FieldVar --> Object
    FieldVar --> Field
    FieldVar --> Owner
    FieldVar --> Name
    
    Special["Special Cases:<br/>• Outer references (this$0)<br/>• Synthetic accessors<br/>• Eclipse-style chained .this"]
    
    FieldVar -.-> Special
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java:26-195]()

#### Key Features

- **Object Tracking**: Maintains the object expression being accessed [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java:28-38]().
- **This Detection**: Can identify when object is `this` and suppress redundant qualification [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java:90-98]().
- **Outer References**: Special handling for inner class `this$0` synthetic fields [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java:67-70]().
- **Eclipse Pattern**: Detects and handles chained Eclipse outer accessors (`a.this.b.this.c.this`) [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java:78-88]().
- **Rewriting**: Can rewrite nested synthetic outer references during de-sugaring [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java:156-170]().

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java:1-195]()

### StaticVariable

`StaticVariable` represents static field access. Unlike `FieldVariable`, it has no object reference and can control whether to use fully-qualified or simple names.

#### Structure

```mermaid
graph LR
    StaticVar["StaticVariable"]
    Type["InferredJavaType<br/>Field type"]
    Owner["JavaTypeInstance<br/>Declaring class"]
    Field["ClassFileField<br/>Field metadata"]
    Name["String fieldName"]
    Simple["boolean knownSimple<br/>Use simple name?"]
    
    StaticVar --> Type
    StaticVar --> Owner
    StaticVar --> Field
    StaticVar --> Name
    StaticVar --> Simple
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java:19-106]()

#### Key Features

- **Name Qualification**: Controls whether to use `ClassName.FIELD` or just `FIELD` via the `knownSimple` flag [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java:21-57]().
- **Simple Copy**: Can create copies with different qualification requirements [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java:49-57]().
- **Final Assignment**: Contexts like final field assignment in static initializers often require simple names [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java:47-52]().
- **Immutable**: Deep clone returns `this` since static references are essentially immutable metadata references [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java:79-81]().

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java:1-106]()

### StackSSALabel

`StackSSALabel` is a special LValue used during intermediate analysis stages (Op02/Op03) to represent stack entries in SSA form. These are eliminated before final output generation.

#### Structure and Purpose

```mermaid
graph TB
    StackSSA["StackSSALabel"]
    ID["long id<br/>Unique identifier"]
    Entry["StackEntry<br/>Stack position metadata"]
    Type["InferredJavaType<br/>Stack slot type"]
    
    StackSSA --> ID
    StackSSA --> Entry
    StackSSA --> Type
    
    Meta["StackEntry provides:<br/>• Source count (creators)<br/>• Usage count (consumers)<br/>• Liveness information"]
    
    Entry -.-> Meta
    
    Usage["Used for:<br/>• Single-use optimization<br/>• SSA transformation<br/>• Expression simplification"]
    
    StackSSA -.-> Usage
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StackSSALabel.java:16-138]()

#### Key Features

- **SSA Identifiers**: Each stack entry gets a unique ID in SSA form [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StackSSALabel.java:17-24]().
- **Usage Tracking**: Delegates to `StackEntry` to determine how many times the value is consumed [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StackSSALabel.java:76-78]().
- **Single-Use Optimization**: If a stack entry has only one creator and one consumer, it can be inlined into the consumer [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StackSSALabel.java:95-103]().

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StackSSALabel.java:1-138]()

### ArrayVariable

`ArrayVariable` represents array element access, combining an array reference and index expression through an `ArrayIndex` object.

#### Structure

```mermaid
graph LR
    ArrayVar["ArrayVariable"]
    ArrayIdx["ArrayIndex<br/>(Expression)"]
    Array["Expression<br/>Array reference"]
    Index["Expression<br/>Index value"]
    Type["InferredJavaType<br/>Element type"]
    
    ArrayVar --> ArrayIdx
    ArrayIdx --> Array
    ArrayIdx --> Index
    ArrayVar --> Type
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/ArrayVariable.java:16-121]()

#### Key Features

- **Composite Structure**: Wraps an `ArrayIndex` expression that handles both array and index [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/ArrayVariable.java:18-23]().
- **Expression Rewriting**: When rewriting, treats the index as an rvalue (since we're not changing the array reference itself) [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/ArrayVariable.java:100-104]().
- **Blacklist Support**: Delegates blacklist checking to the underlying `ArrayIndex` expression [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/ArrayVariable.java:66-68]().

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/ArrayVariable.java:1-121]()

## Variable Factory and Naming

Variables are typically managed and created through the `VariableFactory`, which coordinates with `VariableNamer` implementations.

### Variable Management Flow

```mermaid
graph LR
    Method["Method Entity"]
    Meta["BytecodeMeta"]
    Factory["VariableFactory"]
    Namer["VariableNamerHinted / Default"]
    LVE["LocalVariableEntry<br/>(from Debug Attributes)"]
    
    Method --> Factory
    Meta --> Factory
    Factory --> Namer
    Namer --> LVE
    
    Factory --> LocalVar["LocalVariable"]
```

- **VariableFactory**: Caches variables and handles synthetic argument deduction [src/org/benf/cfr/reader/bytecode/analysis/variables/VariableFactory.java:17-94]().
- **VariableNamerHinted**: Uses `LocalVariableTable` debug attributes to recover original parameter and variable names [src/org/benf/cfr/reader/bytecode/analysis/variables/VariableNamerHinted.java:15-130]().
- **Clash Resolution**: `mutatingRenameUnClash` ensures that variables with overlapping scopes or duplicate names are disambiguated by appending numeric suffixes [src/org/benf/cfr/reader/bytecode/analysis/variables/VariableNamerHinted.java:99-127]().

**Sources:** 
- [src/org/benf/cfr/reader/bytecode/analysis/variables/VariableFactory.java:1-94]()
- [src/org/benf/cfr/reader/bytecode/analysis/variables/VariableNamerHinted.java:1-130]()

## Output Generation

### Declaration Output

The static inner class `LValue.Creation` handles outputting variable declarations by combining type information and the variable name.

```mermaid
graph TD
    Start["LValue.Creation.dump()"]
    CheckAnnot["Has Annotated Type?"]
    CheckVar["Is 'var' keyword?"]
    DumpType["Dump Inferred Type"]
    DumpName["lValue.dump(d, true)"]
    
    Start --> CheckAnnot
    CheckAnnot -- Yes --> DumpAnnot["annotatedCreationType.dump(d)"]
    CheckAnnot -- No --> CheckVar
    CheckVar -- Yes --> DumpVar["d.print('var')"]
    CheckVar -- No --> DumpType
    DumpAnnot --> DumpName
    DumpVar --> DumpName
    DumpType --> DumpName
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/LValue.java:50-68]()

### Reference Output

Each LValue implementation provides its own `dumpInner()` method for generating the Java source string.

| LValue Type | Output Format | Example |
|-------------|---------------|---------|
| `LocalVariable` | Variable name | `count`, `this`, `param` |
| `FieldVariable` | `object.field` (or just `field` if `this`) | `obj.value`, `field` |
| `StaticVariable` | `Class.FIELD` or `FIELD` | `Math.PI`, `MAX_SIZE` |
| `ArrayVariable` | `array[index]` | `arr[i]`, `matrix[0][j]` |
| `StackSSALabel` | `vN` (debugging only) | `v42`, `v103` |

**Sources:**
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java:113-123]()
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java:128-137]()
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java:70-76]()
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/ArrayVariable.java:81-83]()
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StackSSALabel.java:66-73]()

---

# Page: Literals and Type Casting

# Literals and Type Casting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/BadBoolAssignmentRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/BadBoolAssignmentRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/PrimitiveBoxingRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/PrimitiveBoxingRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchPatternRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchPatternRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/InvalidBooleanCastCleaner.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/InvalidBooleanCastCleaner.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/LocalUsageCheck.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/LocalUsageCheck.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/LocalUsageRemover.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/LocalUsageRemover.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/AbstractFunctionInvokation.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/AbstractFunctionInvokation.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ArithmeticMonOperation.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ArithmeticMonOperation.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ArithmeticOperation.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ArithmeticOperation.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/CastExpression.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/CastExpression.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/LValueExpression.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/LValueExpression.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/Literal.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/Literal.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/MemberFunctionInvokation.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/MemberFunctionInvokation.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/StackValue.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/StackValue.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/StaticFunctionInvokation.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/StaticFunctionInvokation.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/SuperFunctionInvokation.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/SuperFunctionInvokation.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/literal/LiteralFolding.java](src/org/benf/cfr/reader/bytecode/analysis/parse/literal/LiteralFolding.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/literal/TypedLiteral.java](src/org/benf/cfr/reader/bytecode/analysis/parse/literal/TypedLiteral.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/rewriters/ConstantFoldingRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/parse/rewriters/ConstantFoldingRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/TypeConstants.java](src/org/benf/cfr/reader/bytecode/analysis/types/TypeConstants.java)
- [src/org/benf/cfr/reader/entities/bootstrap/KnownBootstraps.java](src/org/benf/cfr/reader/entities/bootstrap/KnownBootstraps.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/SwitchClassHelper.java](src/org/benf/cfr/reader/entities/classfilehelpers/SwitchClassHelper.java)
- [src/org/benf/cfr/reader/util/ClassFileVersion.java](src/org/benf/cfr/reader/util/ClassFileVersion.java)

</details>



This page documents CFR's representation and handling of literal values and type casting expressions. It covers the `TypedLiteral` class that represents all literal constants (integers, strings, nulls, class literals, etc.), the `CastExpression` class for explicit type conversions, and the systems for cleaning up redundant casts and handling primitive boxing/unboxing.

## TypedLiteral System

CFR represents all literal values using the `TypedLiteral` class, which combines a literal type discriminator with the actual value and inferred type information.

### Literal Type Hierarchy

The `LiteralType` enum distinguishes between different categories of literals:

| Literal Type | Storage Type | Special Considerations |
|--------------|-------------|------------------------|
| `Integer` | `java.lang.Integer` | Represents `int`, `short`, `byte`, `char`, and `boolean`. |
| `Long` | `java.lang.Long` | Formatted with 'L' suffix. |
| `Double` | `java.lang.Double` | Stored as-is. |
| `Float` | `java.lang.Float` | Formatted with 'f' suffix. |
| `String` | `java.lang.String` | Quoted and escaped via `QuotingUtils`. |
| `NullObject` | `null` | Special null literal. |
| `Class` | `JavaTypeInstance` | Class literal (e.g., `String.class`). |
| `MethodHandle` | `ConstantPoolEntryMethodHandle` | Used for `invokedynamic` / `condy` arguments. |
| `MethodType` | `ConstantPoolEntryMethodType` | Used for `invokedynamic` / `condy` arguments. |
| `DynamicLiteral`| `DynamicLiteral` | Result of a bootstrap method (Java 11+). |

**Sources:**
- [src/org/benf/cfr/reader/bytecode/analysis/parse/literal/TypedLiteral.java:24-35]() (LiteralType definition)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/literal/TypedLiteral.java:42-50]() (TypedLiteral fields)

### Literal Creation and Ambiguity

Literals are often created from the Constant Pool. Because JVM bytecode uses `ICONST_0` and `ICONST_1` for both `int` and `boolean`, CFR must handle this ambiguity.

Title: Literal Creation Flow
```mermaid
graph TD
    CP["ConstantPool"] --> GCPE["TypedLiteral.getConstantPoolEntry()"]
    GCPE --> CPEI["ConstantPoolEntryInteger"]
    GCPE --> CPES["ConstantPoolEntryString"]
    GCPE --> CPEC["ConstantPoolEntryClass"]
    
    CPEI -->|"value 0 or 1"| BoolGuess["TypedLiteral.getBoolean()"]
    CPEI -->|"other value"| IntLit["TypedLiteral.getInt()"]
    
    BoolGuess -->|"Initially"| BType["RawJavaType.BOOLEAN"]
    IntLit --> IType["RawJavaType.INT"]
    
    BType -->|"Type Inference"| Promote["InferredJavaType.forceType(RawJavaType.INT)"]
```

**Sources:**
- [src/org/benf/cfr/reader/bytecode/analysis/parse/literal/TypedLiteral.java:322-383]() (Constant pool mapping)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/literal/TypedLiteral.java:280-285]() (Boolean guessing)

## Literal Formatting and Output

The `dump()` method generates human-readable representations. CFR includes heuristics to make the output look like original source code.

### Hexadecimal Heuristic
CFR decides whether to output an integer/long as hexadecimal using `hexTest()`. It counts distinct hex digits; if there are 3 or fewer (e.g., `0xFF0000` for colors), it favors hex formatting.

**Sources:**
- [src/org/benf/cfr/reader/bytecode/analysis/parse/literal/TypedLiteral.java:161-176]() (Hex test logic)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/literal/TypedLiteral.java:59-69]() (Integer formatting)

### Boolean and Character Handling
If an integer is inferred as a `BOOLEAN`, CFR uses `boolName()`. If it is a `CHAR`, it uses `charName()` to handle escape sequences like `\n`, `\r`, or Unicode escapes for control characters.

**Sources:**
- [src/org/benf/cfr/reader/bytecode/analysis/parse/literal/TypedLiteral.java:114-144]() (Character escaping)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/literal/TypedLiteral.java:146-159]() (Boolean literal output)

## CastExpression System

The `CastExpression` class represents explicit type conversions. It wraps a child `Expression` and maintains an `InferredJavaType` for the target.

Title: CastExpression Interaction
```mermaid
graph TD
    CE["CastExpression"] -->|"wraps"| Child["Expression"]
    CE -->|"target"| IJT["InferredJavaType"]
    
    CE -->|"Method"| CIM["couldBeImplicit()"]
    CE -->|"Method"| RBC["rewriteBoxing()"]
    
    Child -->|"Property"| CIJT["child.getInferredJavaType()"]
    CIM -->|"Uses"| TC["childType.implicitlyCastsTo(tgtType)"]
```

**Sources:**
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/CastExpression.java:26-47]() (Constructor and fields)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/CastExpression.java:73-78]() (Implicit cast check)

### Cast Simplification
CFR provides logic to strip redundant casts.
- **Implicit Casts**: `removeImplicit()` strips casts that Java would perform automatically (e.g., widening).
- **Nested Casts**: `rewriteBoxing()` contains logic to collapse nested casts (e.g., `(A)(B)obj` -> `(A)obj`) if the intermediate cast is redundant or if both are raw types.

**Sources:**
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/CastExpression.java:216-221]() (removeImplicit)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/CastExpression.java:156-198]() (Nested cast collapsing)

## Primitive Boxing and Unboxing

CFR uses the `PrimitiveBoxingRewriter` to "sugar" calls to `Integer.valueOf()` or `intValue()` into implicit Java boxing/unboxing.

### Boxing Processor
Expressions that can involve boxing (like `ArithmeticOperation` or `CastExpression`) implement the `BoxingProcessor` interface. The rewriter calls `rewriteBoxing(PrimitiveBoxingRewriter)` on these expressions during the Op04 pipeline.

**Sources:**
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/PrimitiveBoxingRewriter.java:24-40]() (Rewriter entry point)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ArithmeticOperation.java:32-42]() (BoxingProcessor implementation)

### Sugar Logic
- **Parameters**: `sugarParameterBoxing` handles method arguments, checking if the unboxed version still matches the method prototype.
- **Assignments**: `sugarNonParameterBoxing` handles assignments and other contexts, ensuring the unboxed type still implicitly casts to the target.

**Sources:**
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/PrimitiveBoxingRewriter.java:87-126]() (Parameter sugaring)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/PrimitiveBoxingRewriter.java:146-203]() (Non-parameter sugaring)

## Boolean Cleanup and Type Recovery

Because the JVM treats booleans as integers, decompilation often results in "bad" boolean logic that must be cleaned up.

### Invalid Boolean Casts
The `InvalidBooleanCastCleaner` fixes cases where an `int` is cast to a `boolean`.
- **Transformation**: `(boolean)i` is rewritten as `i != 0`.
- **Boolean to Int**: `(int)bool` is rewritten as `bool ? 1 : 0` if it's used in a numeric context.

**Sources:**
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/InvalidBooleanCastCleaner.java:33-65]() (Cast to comparison transform)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/InvalidBooleanCastCleaner.java:81-106]() (Ternary conversion)

### Bad Boolean Assignments
In Op03, the `BadBoolAssignmentRewriter` handles cases where a boolean is used in an arithmetic operation (like XOR) that actually results in an integer. It forces the boolean operand to be treated as an `int`.

**Sources:**
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/BadBoolAssignmentRewriter.java:24-42]() (Type promotion for bitwise ops)

## Literal Folding
CFR can perform compile-time evaluation of constant expressions through `LiteralFolding`. This is used during analysis to simplify expressions like `1 + 2` or `(int)5.0`.

**Sources:**
- [src/org/benf/cfr/reader/bytecode/analysis/parse/literal/LiteralFolding.java:12-30]() (Folding arithmetic)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ArithmeticOperation.java:100-107]() (Usage in arithmetic)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/CastExpression.java:64-71]() (Usage in casts)

---

# Page: Constructor Invocations

# Constructor Invocations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AnonymousClassConstructorRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AnonymousClassConstructorRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ArrayIndex.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ArrayIndex.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ArrayLength.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ArrayLength.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/InstanceOfExpression.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/InstanceOfExpression.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/NewAnonymousArray.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/NewAnonymousArray.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/NewObject.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/NewObject.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/NewObjectArray.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/NewObjectArray.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/NewPrimitiveArray.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/NewPrimitiveArray.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/expression/StructuredCaseUnassignedExpression.java](src/org/benf/cfr/reader/bytecode/analysis/structured/expression/StructuredCaseUnassignedExpression.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java](src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/BoundSuperCollector.java](src/org/benf/cfr/reader/bytecode/analysis/types/BoundSuperCollector.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java](src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java)

</details>



## Purpose and Scope

This page documents CFR's constructor invocation system, which is responsible for recognizing and reconstructing constructor calls from bytecode. Java bytecode separates object creation (the `NEW` instruction) from initialization (the constructor call via `INVOKESPECIAL`). This system collects these separate operations and condenses them back into unified `new` expressions suitable for Java source code.

The system handles:
- Simple constructor invocations (`new ClassName(args)`)
- Anonymous inner class instantiations with inline class definitions
- Method-scoped local class instantiations
- Generic type inference for constructor expressions
- Hidden constructor arguments (e.g., outer `this` references)
- Array allocations (primitive, object, and anonymous)

For general expression handling, see [Expression System](#8). For type inference details, see [Type Inference and Resolution](#6.3).

## System Overview

The constructor invocation system operates in two phases during the Op03 to Op04 transformation:

1. **Collection Phase**: The `CreationCollector` scans statements to identify `NewObject` expressions and their corresponding `MemberFunctionInvokation` constructor calls.
2. **Condensation Phase**: Matched pairs are merged into unified `AbstractConstructorInvokation` expressions.

Title: Constructor Collection and Condensation Flow
```mermaid
graph TB
    subgraph "Input: Op03 Statements"
        NewStmt["Statement: lvalue = NewObject"]
        InitStmt["Statement: lvalue.<init>(args)"]
    end
    
    subgraph "Collection Phase"
        Collector["CreationCollector"]
        NewMap["collectedCreations<br/>Map&lt;LValue, List&lt;StatementContainer&gt;&gt;"]
        InitList["collectedConstructions<br/>List&lt;Pair&lt;LValue, StatementPair&gt;&gt;"]
    end
    
    subgraph "Condensation Phase"
        Matcher["Match NewObject with &lt;init&gt;<br/>by LValue"]
        TypeCheck{"Is Anonymous<br/>Inner Class?"}
        AnonCtor["ConstructorInvokationAnonymousInner"]
        SimpleCtor["ConstructorInvokationSimple"]
    end
    
    subgraph "Output: Unified Expression"
        Result["new Class(args)<br/>or<br/>new BaseClass(args) { ... }"]
    end
    
    NewStmt --> Collector
    InitStmt --> Collector
    Collector --> NewMap
    Collector --> InitList
    
    NewMap --> Matcher
    InitList --> Matcher
    
    Matcher --> TypeCheck
    TypeCheck -->|Yes| AnonCtor
    TypeCheck -->|No| SimpleCtor
    
    AnonCtor --> Result
    SimpleCtor --> Result
```
Sources: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:38-278]()

## CreationCollector Architecture

The `CreationCollector` class maintains two separate collections to track the components of constructor invocations:

| Collection | Type | Purpose |
|------------|------|---------|
| `collectedCreations` | `Map<LValue, List<StatementContainer>>` | Maps variables to their `NewObject` allocation statements. [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:59-64]() |
| `collectedConstructions` | `List<Pair<LValue, StatementPair<MemberFunctionInvokation>>>` | Stores constructor invocation calls paired with their target variables. [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:58-58]() |

### Collection Methods

Title: CreationCollector Method Mapping
```mermaid
graph LR
    subgraph "Statement Analysis"
        AssignStmt["AssignmentSimple<br/>lval = NewObject"]
        ExprStmt["ExpressionStatement<br/>lval.<init>(args)"]
    end
    
    subgraph "CreationCollector Methods"
        CollectCreation["collectCreation()<br/>Tracks NewObject"]
        CollectConstruction["collectConstruction()<br/>Tracks &lt;init&gt; calls"]
    end
    
    subgraph "Internal Storage"
        CreationMap["collectedCreations"]
        ConstructionList["collectedConstructions"]
    end
    
    AssignStmt --> CollectCreation
    ExprStmt --> CollectConstruction
    
    CollectCreation --> CreationMap
    CollectConstruction --> ConstructionList
```
Sources: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:72-104]()

### Collection Phase Implementation

The `collectCreation` method identifies `NewObject` expressions:
- Filters for `StackSSALabel` or `LocalVariable` left-hand values. [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:73-74]()
- Stores the statement location indexed by the variable. [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:75-75]()

The `collectConstruction` method identifies constructor invocation calls:
- Handles three expression types for the invocation target: `StackValue`, `LValueExpression`, or an inline `NewObject`. [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:85-98]()
- Records the `MemberFunctionInvokation` paired with the target variable via `markConstruction`. [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:102-104]()

## Condensation Phase

The `condenseConstructions` method performs the transformation from separate allocation/init calls into a single expression.

### Index Validation
The condensation phase performs a heuristic check to ensure the `NewObject` statement precedes the constructor invocation:
```java
if (creation.getIndex().isBackJumpFrom(idx)) { ... }
```
This prevents incorrect matching when a variable is reused across multiple scopes. [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:125-130]()

### Anonymous Inner Class Detection
CFR checks if the class being instantiated is an anonymous class via `InnerClassInfo.isAnonymousClass()`. [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:141-141]()
- If true, it creates a `ConstructorInvokationAnonymousInner`. [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:146-151]()
- It attempts to load the `ClassFile` for the anonymous class to infer the base type. [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java:36-45]()

## Constructor Expression Types

### ConstructorInvokationSimple
`ConstructorInvokationSimple` represents standard constructor calls for regular classes. [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java:23-23]()

Key features:
- **Hidden Arguments**: The `dumpInner` method filters out synthetic arguments, such as the outer `this` reference for non-static inner classes. [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java:66-80]()
- **Method-Scoped Classes**: Identifies local classes defined inside methods via `isAnonymousMethodType`. [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java:103-109]()
- **Varargs Support**: Implements `rewriteVarArgs` to handle variable argument lists. [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java:134-141]()

### ConstructorInvokationAnonymousInner
Handles anonymous inner classes which inline the class definition at the construction site. [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java:20-20]()

- **Base Type Resolution**: Uses `BindingSuperContainer.getMostLikelyAnonymousType()` to determine which type to display after the `new` keyword if the class file is missing. [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java:75-92]()
- **Enum Support**: Includes `dumpForEnum` for anonymous classes defined as enum constants. [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java:109-116]()

## Array Allocations

CFR uses specialized expressions for different array creation patterns:

| Class | Purpose | Source |
|-------|---------|--------|
| `NewPrimitiveArray` | `new int[5]` | [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/NewPrimitiveArray.java:18-18]() |
| `NewObjectArray` | `new Object[5][5]` | [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/NewObjectArray.java:20-20]() |
| `NewAnonymousArray` | `new int[]{1, 2, 3}` | [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/NewAnonymousArray.java:26-26]() |

### Anonymous Array Initialization
`NewAnonymousArray` handles array literals. It determines if the type can be omitted (completely anonymous) or if it must be explicitly declared (e.g., `new String[]{...}`). [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/NewAnonymousArray.java:86-89]()

## Type Inference in Invocations

Constructor types are managed via `InferredJavaType` with `Source.CONSTRUCTOR`. [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:48-48]()

Title: Type Entity Mapping
```mermaid
classDiagram
    class InferredJavaType {
        <<Entity>>
        Source source
        JavaTypeInstance type
    }
    class ConstructorInvokationSimple {
        <<Entity>>
        InferredJavaType constructionType
    }
    class CreationCollector {
        <<Logic>>
        condenseConstructions()
    }
    class BindingSuperContainer {
        <<Logic>>
        getMostLikelyAnonymousType()
    }
    
    CreationCollector ..> ConstructorInvokationSimple : Creates
    ConstructorInvokationSimple --> InferredJavaType : Holds
    BindingSuperContainer ..> InferredJavaType : Resolves
```
Sources: [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:39-60](), [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:134-138](), [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java:75-75]()

### Generic Handling
When creating a `ConstructorInvokationSimple`, CFR checks if the `constructionType` contains generic information. If the type is a `JavaGenericBaseInstance` with wildcards, it attempts to strip them for the final display type. [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java:52-58]()

## Post-Processing: DUP and NOP
The `CreationCollector` also handles side effects of the condensation:
- **NOPing**: After a `NewObject` and constructor call are merged, the original `NewObject` statement is replaced with a `Nop`. [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:247-252]()
- **DUP Handling**: In `moveDupPostCreation`, CFR handles cases where a `DUP` instruction occurred between the `NEW` and the `<init>` call, ensuring the duplicated value remains valid after condensation. [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:257-277]()

Sources: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:1-278](), [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java:1-146](), [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java:1-144](), [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/NewAnonymousArray.java:1-174]()

---

# Page: Pattern Matching System

# Pattern Matching System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/BadCompareRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/BadCompareRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/CollectMatch.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/CollectMatch.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/DeadMethodRemover.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/DeadMethodRemover.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/EmptyMatchResultCollector.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/EmptyMatchResultCollector.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/KleeneN.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/KleeneN.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/KleenePlus.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/KleenePlus.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/KleeneStar.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/KleeneStar.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/MatchIterator.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/MatchIterator.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/MatchResultCollector.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/MatchResultCollector.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/MatchSequence.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/MatchSequence.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/Matcher.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/Matcher.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/ResetAfterTest.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/ResetAfterTest.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/LValue.java](src/org/benf/cfr/reader/bytecode/analysis/parse/LValue.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/AbstractLValue.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/AbstractLValue.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/ArrayVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/ArrayVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StackSSALabel.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StackSSALabel.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java](src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java)
- [src/org/benf/cfr/reader/bytecode/analysis/variables/Ident.java](src/org/benf/cfr/reader/bytecode/analysis/variables/Ident.java)
- [src/org/benf/cfr/reader/bytecode/analysis/variables/VariableFactory.java](src/org/benf/cfr/reader/bytecode/analysis/variables/VariableFactory.java)

</details>



## Purpose and Scope

The Pattern Matching System provides a flexible framework for identifying and matching specific expression and statement patterns during bytecode analysis. This system enables CFR to recognize compiler-generated code patterns, idioms, and obfuscated constructs, allowing specialized rewriters to transform them into more readable Java source code.

This page covers the wildcard matching infrastructure, wildcard types, matching state machine, and expression rewriting integration. For information about expression rewriting that uses this system, see [Expression System](8). For control flow pattern recognition, see [Control Flow Analysis](7).

## Architecture Overview

The pattern matching system is built around the `WildcardMatch` factory class, which creates and manages various wildcard types. Each wildcard type acts as a placeholder that can match specific expression or lvalue constructs and capture the matched value for later use.

### Natural Language to Code Entity Mapping: Wildcard Storage

| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Wildcard Factory** | `WildcardMatch` | Central manager for all wildcard instances and their matching state. [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:37-37]() |
| **LValue Map** | `lValueMap` | Stores named `LValueWildcard` instances. [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:42-42]() |
| **Expression Map** | `expressionMap` | Stores named `ExpressionWildcard` instances. [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:44-44]() |
| **Function Map** | `memberFunctionMap` | Stores named `MemberFunctionInvokationWildcard` instances. [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:46-46]() |
| **State Reset** | `reset()` | Clears all captured matches in all internal maps. [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:65-82]() |

### Wildcard Hierarchy and Data Flow

```mermaid
graph TB
    subgraph "WildcardMatch Factory"
        WM["WildcardMatch<br/>Factory & State Manager"]
        
        subgraph "Wildcard Storage Maps"
            LVM["lValueMap<br/>Map&lt;String, LValueWildcard&gt;"]
            EWM["expressionMap<br/>Map&lt;String, ExpressionWildcard&gt;"]
            MFM["memberFunctionMap<br/>Map&lt;String, MemberFunctionInvokationWildcard&gt;"]
            SFM["staticFunctionMap<br/>Map&lt;String, StaticFunctionInvokationWildcard&gt;"]
            NAM["newArrayWildcardMap<br/>Map&lt;String, NewArrayWildcard&gt;"]
            CWM["constructorWildcardMap<br/>Map&lt;String, ConstructorInvokationSimpleWildcard&gt;"]
            SVW["staticVariableWildcardMap<br/>Map&lt;String, StaticVariableWildcard&gt;"]
        end
    end
    
    subgraph "Wildcard Interface"
        WildcardIf["Wildcard&lt;T&gt;<br/>Interface"]
        Methods["getMatch() : T<br/>resetMatch()"]
    end
    
    subgraph "Concrete Wildcards"
        LVW["LValueWildcard<br/>implements LValue"]
        EW["ExpressionWildcard<br/>extends AbstractBaseExpressionWildcard"]
        MFIW["MemberFunctionInvokationWildcard"]
        SFIW["StaticFunctionInvokationWildcard"]
    end
    
    WM --> LVM
    WM --> EWM
    WM --> MFM
    WM --> SFM
    
    LVM --> LVW
    EWM --> EW
    MFM --> MFIW
    SFM --> SFIW
    
    LVW -.implements.-> WildcardIf
    EW -.implements.-> WildcardIf
    MFIW -.implements.-> WildcardIf
    
    WildcardIf --> Methods
```
**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:37-58]()

## Wildcard Types

The system provides specialized wildcard types for different AST node types. Each wildcard can optionally constrain the match based on specific properties.

### LValue Wildcards

| Wildcard Type | Purpose | Constraints |
|---------------|---------|-------------|
| `LValueWildcard` | Matches any `LValue` | Optional `Predicate<LValue>` test. [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:322-330]() |
| `StackLabelWildCard` | Matches `StackSSALabel` | Type compatible. [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:93-100]() |
| `StaticVariableWildcard` | Matches static field access | Class type, optional name match. [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:465-475]() |

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:93-100](), [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:322-330](), [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:465-475]()

### Expression Wildcards

| Wildcard Type | Matches | Key Parameters |
|---------------|---------|----------------|
| `ExpressionWildcard` | Any `Expression` | Matches all expressions. [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:601-601]() |
| `NewArrayWildcard` | Array creation | `numSizedDims`, `numTotalDims`. [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:797-802]() |
| `CastExpressionWildcard` | `CastExpression` | Target type and inner expression. [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:1097-1102]() |
| `ArithmeticMutationWildcard` | Compound assignments | Optional `LValue`, `Expression`, `ArithOp`. [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:1040-1045]() |

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:601-601](), [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:797-802](), [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:1040-1045](), [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:1097-1102]()

## Matching State Machine

The matching mechanism is implemented through overridden `equals()` methods in each wildcard type. This allows wildcards to be used directly in expression comparisons against real AST nodes.

```mermaid
stateDiagram-v2
    [*] --> Unmatched
    
    Unmatched --> Evaluating : equals(target) called
    
    Evaluating --> Captured : First match (constraints pass)
    Evaluating --> Unmatched : Constraints fail
    
    Captured --> Comparing : Subsequent equals(target)
    
    Comparing --> Captured : Target equals capturedValue
    Comparing --> Failed : Target mismatch
    
    Failed --> [*]
    Captured --> Unmatched : resetMatch() called
    
    note right of Captured
        matchedValue != null
        Subsequent calls enforce
        identity/equality with capture
    end note
```

### Matching Logic Implementation

For most wildcard types, such as `ExpressionWildcard`, the matching logic follows this pattern:

1.  **Capture Phase**: If `matchedValue` is null, the wildcard accepts the incoming object as a match and stores it. [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:608-612]()
2.  **Verification Phase**: If `matchedValue` is already set, the wildcard compares the incoming object against the stored value using `equals()`. [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:614-616]()
3.  **Constraint Enforcement**: Specialized wildcards like `MemberFunctionInvokationWildcard` check specific fields (e.g., method name, argument count) before capturing. [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:710-745]()

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:608-616](), [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:710-745]()

## Integration with Expression Rewriting

The pattern matching system is heavily utilized by rewriters like `SyntheticAccessorRewriter` to identify and remove compiler-generated access methods.

### Natural Language to Code Entity Mapping: Rewriting Patterns

| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Pattern Definition** | `WildcardMatch` usage | Defining AST shapes to look for in `rewriteFunctionExpression`. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java:102-107]() |
| **Expression Visitor** | `rewriteExpression` | Entry point for scanning expressions for matches. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java:83-94]() |
| **Captured Value Access** | `getMatch()` | Retrieving the specific `LValue` or `Expression` that filled a wildcard slot. [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:335-337]() |

### Pattern Matching in SyntheticAccessorRewriter

The `SyntheticAccessorRewriter` uses wildcards to match various synthetic patterns like `access$000(obj, val)`.

```mermaid
sequenceDiagram
    participant SAR as SyntheticAccessorRewriter
    participant WM as WildcardMatch
    participant SFI as StaticFunctionInvokation
    
    SAR->>WM: getLValueWildcard("obj")
    SAR->>WM: getExpressionWildCard("val")
    SAR->>SAR: Build Pattern: access$0(obj, val)
    
    SAR->>SFI: equals(Pattern)
    Note over SFI, WM: Wildcards capture "obj" and "val" instances
    
    alt Match Successful
        SAR->>WM: getLValueWildcard("obj").getMatch()
        SAR->>WM: getExpressionWildCard("val").getMatch()
        SAR->>SAR: Construct AssignmentExpression(obj, val)
    end
    SAR->>WM: reset()
```

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java:83-107](), [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:65-82]()

## Match Utilities and Iterators

For matching sequences of statements (rather than single expressions), CFR provides a matching utility framework.

| Class | Purpose |
| :--- | :--- |
| `MatchIterator` | Wraps a list of statements to provide a cursor-based matching interface. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/MatchIterator.java:7-9]() |
| `MatchSequence` | A matcher that requires a specific sequence of sub-matchers to succeed in order. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/MatchSequence.java:10-10]() |
| `KleeneStar` | Matches zero or more occurrences of a specific pattern. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/KleeneStar.java:9-9]() |
| `ResetAfterTest` | Ensures the `MatchIterator` is rewound if a match attempt fails. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/ResetAfterTest.java:10-10]() |

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/MatchIterator.java:7-14](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/MatchSequence.java:10-10]()

---

# Page: Output Generation

# Output Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFakeDecompFailure.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFakeDecompFailure.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java](src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumper.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumper.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnnotation.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnnotation.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperRecord.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperRecord.java)
- [src/org/benf/cfr/reader/mapping/Mapping.java](src/org/benf/cfr/reader/mapping/Mapping.java)
- [src/org/benf/cfr/reader/state/TypeUsageCollectingDumper.java](src/org/benf/cfr/reader/state/TypeUsageCollectingDumper.java)
- [src/org/benf/cfr/reader/util/output/AbstractDumper.java](src/org/benf/cfr/reader/util/output/AbstractDumper.java)
- [src/org/benf/cfr/reader/util/output/BlockCommentState.java](src/org/benf/cfr/reader/util/output/BlockCommentState.java)
- [src/org/benf/cfr/reader/util/output/DelegatingDumper.java](src/org/benf/cfr/reader/util/output/DelegatingDumper.java)
- [src/org/benf/cfr/reader/util/output/Dumper.java](src/org/benf/cfr/reader/util/output/Dumper.java)
- [src/org/benf/cfr/reader/util/output/MovableDumperContext.java](src/org/benf/cfr/reader/util/output/MovableDumperContext.java)
- [src/org/benf/cfr/reader/util/output/StreamDumper.java](src/org/benf/cfr/reader/util/output/StreamDumper.java)
- [src/org/benf/cfr/reader/util/output/ToStringDumper.java](src/org/benf/cfr/reader/util/output/ToStringDumper.java)
- [src/org/benf/cfr/reader/util/output/TokenStreamDumper.java](src/org/benf/cfr/reader/util/output/TokenStreamDumper.java)

</details>



## Purpose and Scope

This document describes CFR's output generation system, which transforms fully analyzed `ClassFile` structures into readable Java source code. The output system uses a strategy pattern where specialized dumpers handle different Java class types (normal classes, enums, interfaces, annotations, records, and anonymous inner classes).

This page covers the final stage of decompilation. For information about the analysis pipeline that produces the structures being dumped, see [Bytecode Analysis Pipeline](#4). For details on the `ClassFile` and structured statement representations, see [Class File System](#5) and [Structured Statement System](#11).

## System Architecture

The output generation system is organized around the `ClassFileDumper` interface, which defines the contract for converting a `ClassFile` into text output. Each major Java construct has a specialized dumper implementation.

### Dumper Interface and Strategy Pattern

```mermaid
graph TB
    ClassFile["ClassFile<br/>(Analyzed Class)"]
    SelectDumper{"Select Dumper<br/>Based on Class Type"}
    
    Interface["ClassFileDumperInterface"]
    Normal["ClassFileDumperNormal"]
    Enum["ClassFileDumperEnum"]
    Annotation["ClassFileDumperAnnotation"]
    Record["ClassFileDumperRecord"]
    Anonymous["ClassFileDumperAnonymousInner"]
    
    AbstractBase["AbstractClassFileDumper<br/>Base Services"]
    DumperIface["ClassFileDumper<br/>Interface"]
    
    Output["Dumper<br/>(Output Stream)"]
    
    ClassFile --> SelectDumper
    
    SelectDumper -->|"isInterface()"| Interface
    SelectDumper -->|"isEnum()"| Enum
    SelectDumper -->|"isAnnotation()"| Annotation
    SelectDumper -->|"isRecord()"| Record
    SelectDumper -->|"isAnonymous()"| Anonymous
    SelectDumper -->|"default"| Normal
    
    Interface --> AbstractBase
    Normal --> AbstractBase
    Enum --> AbstractBase
    Annotation --> AbstractBase
    Record --> AbstractBase
    Anonymous --> AbstractBase
    
    AbstractBase --> DumperIface
    
    DumperIface -->|"dump(classFile, innerClass, d)"| Output
    
    Output --> FileOutput["File System"]
    Output --> StringOutput["ToStringDumper<br/>(String Buffer)"]
    Output --> TokenOutput["TokenStreamDumper<br/>(Token Stream)"]
```

**Diagram: Dumper Selection Strategy**

The `ClassFileDumper` interface defines two key methods:
- `dump(ClassFile, InnerClassDumpType, Dumper)`: Generates output for the class. [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumper.java:23-23]()
- `collectTypeUsages(TypeUsageCollector)`: Collects types referenced by the dumper (used for import generation). [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumper.java:25-25]()

The `InnerClassDumpType` enum distinguishes between top-level classes (`NOT`), inner classes (`INNER_CLASS`), and inline anonymous classes (`INLINE_CLASS`), affecting what headers and imports are generated. [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumper.java:8-14]()

### Dumper Architecture

The `Dumper` interface provides the actual output primitives. Unlike the `ClassFileDumper` (which handles class structure), the `Dumper` handles text formatting and stream management. [src/org/benf/cfr/reader/util/output/Dumper.java:21-21]()

Key implementations include:
- `StreamDumper`: Base for file-based or console output. [src/org/benf/cfr/reader/util/output/StreamDumper.java:17-17]()
- `ToStringDumper`: Buffers output into a `StringBuilder` for programmatic access. [src/org/benf/cfr/reader/util/output/ToStringDumper.java:16-16]()
- `TokenStreamDumper`: Emits structured tokens for syntax highlighting or IDE integration. [src/org/benf/cfr/reader/util/output/TokenStreamDumper.java:26-26]()

For details, see [Dumper Architecture](#9.1).

**Sources:** [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumper.java:8-32](), [src/org/benf/cfr/reader/util/output/Dumper.java:21-115](), [src/org/benf/cfr/reader/util/output/StreamDumper.java:17-40]()

## Abstract Base Services

The `AbstractClassFileDumper` class provides common functionality shared by all dumper implementations. These services handle recurring patterns in Java source generation.

```mermaid
graph TB
    subgraph "AbstractClassFileDumper"
        TopHeader["dumpTopHeader()<br/>line 54"]
        Imports["dumpImports()<br/>line 111"]
        Annotations["dumpAnnotations()<br/>line 235"]
        Methods["dumpMethods()<br/>line 200"]
        Comments["dumpComments()<br/>line 229"]
        AccessFlags["getAccessFlagsString()<br/>line 37"]
    end
    
    "DCCommonState" --> TopHeader
    "DCCommonState" --> Imports
    
    "ClassFile" --> TopHeader
    "ClassFile" --> Imports
    "ClassFile" --> Annotations
    "ClassFile" --> Methods
    "ClassFile" --> Comments
    
    "TypeUsageInformation" --> Imports
    TopHeader --> "Dumper"
    Imports --> "Dumper"
    Annotations --> "Dumper"
    Methods --> "Dumper"
    Comments --> "Dumper"
```

**Diagram: Abstract Dumper Services**

### Header Generation

The `dumpTopHeader()` method generates the file header with CFR version information and optional decompiler warnings. [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:54-64]()

When `DECOMPILER_COMMENTS` is enabled, it lists all referenced types that couldn't be loaded from the classpath. [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:65-87]()

### Import Management

Import generation is a sophisticated multi-pass process that filters and sorts types:
- **Inner Classes**: Removes inner class types but ensures the base outer class is imported. [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:123-132]()
- **Default Package**: Removes types in the empty package. [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:139-144]()
- **java.lang**: Optionally hides standard library imports. [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:150-157]()

For details, see [Output Formatting](#9.4).

**Sources:** [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:35-198]()

## Class-Specific Dumpers

Each Java construct type has a specialized dumper that understands its unique syntax and semantics.

### Specialized Dumper Types

- **Normal Class**: `ClassFileDumperNormal` handles standard class declarations and access flags like `ACC_ABSTRACT` or `ACC_FINAL`. [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java:13-13]()
- **Interface**: `ClassFileDumperInterface` manages interface headers and special `package-info.java` logic. [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java:16-16]()
- **Annotation**: `ClassFileDumperAnnotation` generates `@interface` declarations. [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnnotation.java:10-10]()
- **Anonymous Inner**: `ClassFileDumperAnonymousInner` is used inline during expression dumping, taking arguments for constructor parameters. [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java:16-27]()

For details, see [Class-Specific Dumpers](#9.2).

**Sources:** [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java:1-81](), [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java:1-110](), [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java:1-105]()

## Enum Desugaring

Enums require extensive preprocessing because the compiler generates substantial synthetic code. The `EnumClassRewriter` analyzes and hides this synthetic code while extracting the essential enum declarations. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:43-43]()

### Rewriting Process
1. **Static Init Analysis**: Scans `<clinit>` for enum entry assignments. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:106-107]()
2. **Synthetic Hiding**: Marks `values()`, `valueOf()`, and the `$VALUES` field as hidden. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:120-124]()
3. **Constructor Cleanup**: Removes the implicit `name` and `ordinal` arguments from constructors. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:143-147]()
4. **Custom Dumper**: Assigns a `ClassFileDumperEnum` to handle the specific comma-separated entry syntax. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:153-153]()

For details, see [Enum Desugaring](#9.3).

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:43-153](), [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:22-32]()

## Output Formatting

The final stage involves applying formatting rules to the collected class components.

| Component | Logic | Source |
|-----------|-------|--------|
| **Access Flags** | Filtered by class type (e.g., interfaces skip `ACC_ABSTRACT`) | [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:37-44]() |
| **Methods** | Iterates through visible methods, dumping prototypes and structured bodies | [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:200-227]() |
| **Fields** | Dumps declarations, optionally hiding synthetic or desugared fields | [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java:63-69]() |
| **Failure Blocks** | If decompilation fails, a `StructuredFakeDecompFailure` block is dumped with a stack trace | [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFakeDecompFailure.java:16-35]() |

For details, see [Output Formatting](#9.4).

**Sources:** [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:200-227](), [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFakeDecompFailure.java:16-35]()

---

# Page: Dumper Architecture

# Dumper Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/CfrDriverImpl.java](src/org/benf/cfr/reader/CfrDriverImpl.java)
- [src/org/benf/cfr/reader/api/CfrDriver.java](src/org/benf/cfr/reader/api/CfrDriver.java)
- [src/org/benf/cfr/reader/api/ClassFileSource.java](src/org/benf/cfr/reader/api/ClassFileSource.java)
- [src/org/benf/cfr/reader/api/OutputSinkFactory.java](src/org/benf/cfr/reader/api/OutputSinkFactory.java)
- [src/org/benf/cfr/reader/api/SinkReturns.java](src/org/benf/cfr/reader/api/SinkReturns.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFakeDecompFailure.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFakeDecompFailure.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java](src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumper.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumper.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnnotation.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnnotation.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperRecord.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperRecord.java)
- [src/org/benf/cfr/reader/mapping/Mapping.java](src/org/benf/cfr/reader/mapping/Mapping.java)
- [src/org/benf/cfr/reader/state/TypeUsageCollectingDumper.java](src/org/benf/cfr/reader/state/TypeUsageCollectingDumper.java)
- [src/org/benf/cfr/reader/util/output/AbstractDumper.java](src/org/benf/cfr/reader/util/output/AbstractDumper.java)
- [src/org/benf/cfr/reader/util/output/BlockCommentState.java](src/org/benf/cfr/reader/util/output/BlockCommentState.java)
- [src/org/benf/cfr/reader/util/output/DelegatingDumper.java](src/org/benf/cfr/reader/util/output/DelegatingDumper.java)
- [src/org/benf/cfr/reader/util/output/Dumper.java](src/org/benf/cfr/reader/util/output/Dumper.java)
- [src/org/benf/cfr/reader/util/output/FileDumper.java](src/org/benf/cfr/reader/util/output/FileDumper.java)
- [src/org/benf/cfr/reader/util/output/InternalDumperFactoryImpl.java](src/org/benf/cfr/reader/util/output/InternalDumperFactoryImpl.java)
- [src/org/benf/cfr/reader/util/output/MovableDumperContext.java](src/org/benf/cfr/reader/util/output/MovableDumperContext.java)
- [src/org/benf/cfr/reader/util/output/SinkDumperFactory.java](src/org/benf/cfr/reader/util/output/SinkDumperFactory.java)
- [src/org/benf/cfr/reader/util/output/StdIODumper.java](src/org/benf/cfr/reader/util/output/StdIODumper.java)
- [src/org/benf/cfr/reader/util/output/StreamDumper.java](src/org/benf/cfr/reader/util/output/StreamDumper.java)
- [src/org/benf/cfr/reader/util/output/StringStreamDumper.java](src/org/benf/cfr/reader/util/output/StringStreamDumper.java)
- [src/org/benf/cfr/reader/util/output/ToStringDumper.java](src/org/benf/cfr/reader/util/output/ToStringDumper.java)
- [src/org/benf/cfr/reader/util/output/TokenStreamDumper.java](src/org/benf/cfr/reader/util/output/TokenStreamDumper.java)

</details>



## Purpose and Scope

This document describes the architecture of CFR's output generation system, focusing on the foundational abstractions that convert fully-analyzed `ClassFile` objects into formatted Java source code. It covers:

- The `ClassFileDumper` interface and its strategy pattern implementation.
- The `AbstractClassFileDumper` base class and common services.
- The `Dumper` interface and its various implementations (File, Stream, Token).
- The relationship between dumpers, factories, and the output generation pipeline.

## Architecture Overview

The dumper architecture uses a strategy pattern where each type of Java construct (class, enum, interface, annotation, record, anonymous inner class) has a specialized `ClassFileDumper` implementation. These dumpers interact with a `Dumper` abstraction that handles the physical writing to various outputs (files, strings, or token streams).

### System Component Diagram

```mermaid
graph TB
    subgraph "Entity Space"
        ClassFile["ClassFile"]
        Method["Method"]
        Field["ClassFileField"]
    end

    subgraph "Dumper Strategy Space"
        CFD_IFace["ClassFileDumper (Interface)"]
        AbstractCFD["AbstractClassFileDumper"]
        CFD_Normal["ClassFileDumperNormal"]
        CFD_Enum["ClassFileDumperEnum"]
        CFD_Anon["ClassFileDumperAnonymousInner"]
    end

    subgraph "Output Sink Space"
        Dumper_IFace["Dumper (Interface)"]
        StreamDumper["StreamDumper (Abstract)"]
        FileDumper["FileDumper"]
        ToStringDumper["ToStringDumper"]
        TokenStreamDumper["TokenStreamDumper"]
    end

    ClassFile -->|"uses"| CFD_IFace
    CFD_IFace <|-- AbstractCFD
    AbstractCFD <|-- CFD_Normal
    AbstractCFD <|-- CFD_Enum
    AbstractCFD <|-- CFD_Anon

    CFD_IFace -->|"writes to"| Dumper_IFace
    Dumper_IFace <|-- StreamDumper
    Dumper_IFace <|-- ToStringDumper
    StreamDumper <|-- FileDumper
    Dumper_IFace <|-- TokenStreamDumper
```
**Sources:** [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumper.java:1-33](), [src/org/benf/cfr/reader/util/output/Dumper.java:1-115](), [src/org/benf/cfr/reader/util/output/StreamDumper.java:17-31]()

## ClassFileDumper Interface

The `ClassFileDumper` interface defines the contract for converting a `ClassFile` into formatted source code. It uses a strategy pattern where the `ClassFile` delegates dumping to its configured dumper implementation.

### Interface Contract

The interface defines:

| Member | Purpose |
|--------|---------|
| `dump(ClassFile, InnerClassDumpType, Dumper)` | Primary method that outputs the class structure. Returns the `Dumper` for chaining. [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumper.java:12-12]() |
| `collectTypeUsages(TypeUsageCollector)` | Allows dumpers to register additional types they need (used by enum dumpers to register constructor arguments). [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumper.java:14-14]() |

The `InnerClassDumpType` enum [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumper.java:16-32]() controls output behavior: `NOT` for top-level classes (triggers imports/package), `INNER_CLASS` for named inner classes, and `INLINE_CLASS` for anonymous/inline references.

**Sources:** [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumper.java:8-32]()

## AbstractClassFileDumper Base Class

`AbstractClassFileDumper` provides shared functionality for all concrete dumper implementations, providing consistent formatting for common elements.

### Key Implementation Details

- **dumpTopHeader** [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:54-93](): Outputs the CFR header, version info, and warnings for classes that could not be loaded. It also handles the `package` declaration.
- **dumpImports** [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:111-198](): Retrieves shortened class types from `TypeUsageInformation`, filters out classes from the same package, handles inner class transitive outer imports, and optionally hides `java.lang` imports.
- **getAccessFlagsString** [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:37-44](): Filters a set of `AccessFlag` objects against a list of "dumpable" flags for a specific context (e.g., class vs method).

**Sources:** [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:35-243]()

## Dumper Implementations

The `Dumper` interface [src/org/benf/cfr/reader/util/output/Dumper.java:21-115]() provides the low-level API for generating output. It abstracts away whether the output is a file, a string, or a stream of tokens for an IDE.

### Output Stream Hierarchy

```mermaid
classDiagram
    class Dumper {
        <<interface>>
        +print(String)
        +newln()
        +keyword(String)
        +indent(int)
    }
    class AbstractDumper {
        <<abstract>>
        #MovableDumperContext context
    }
    class StreamDumper {
        <<abstract>>
        #write(String)
    }
    class FileDumper {
        -BufferedWriter writer
    }
    class ToStringDumper {
        -StringBuilder sb
    }
    class TokenStreamDumper {
        -Sink sink
    }

    Dumper <|.. AbstractDumper
    AbstractDumper <|-- StreamDumper
    AbstractDumper <|-- ToStringDumper
    AbstractDumper <|-- TokenStreamDumper
    StreamDumper <|-- FileDumper
```
**Sources:** [src/org/benf/cfr/reader/util/output/AbstractDumper.java:1-20](), [src/org/benf/cfr/reader/util/output/StreamDumper.java:17-40](), [src/org/benf/cfr/reader/util/output/FileDumper.java:14-23](), [src/org/benf/cfr/reader/util/output/ToStringDumper.java:16-20](), [src/org/benf/cfr/reader/util/output/TokenStreamDumper.java:26-45]()

### Implementation Details

| Class | Purpose | Key Logic |
|-------|---------|-----------|
| `FileDumper` | Writes decompiled code to `.java` files. | Handles directory creation and filename truncation for long class names [src/org/benf/cfr/reader/util/output/FileDumper.java:27-41](). |
| `ToStringDumper` | Accumulates output in a `StringBuilder`. | Used for quick conversions and internal debugging via `ToStringDumper.toString(Dumpable)` [src/org/benf/cfr/reader/util/output/ToStringDumper.java:21-24](). |
| `TokenStreamDumper` | Emits tokens to an `OutputSinkFactory.Sink`. | Supports rich output where tokens are typed (e.g., `KEYWORD`, `IDENTIFIER`) for syntax highlighting in external tools [src/org/benf/cfr/reader/util/output/TokenStreamDumper.java:153-162](). |
| `StreamDumper` | Base for text-based streams. | Manages indentation logic [src/org/benf/cfr/reader/util/output/StreamDumper.java:158-165]() and pending carriage returns [src/org/benf/cfr/reader/util/output/StreamDumper.java:167-174](). |

## Integration with Enum Desugaring

The dumper architecture is tightly coupled with the desugaring pipeline. For example, `EnumClassRewriter` transforms the structured code of an enum and then attaches a specialized dumper.

### Enum Dumping Flow

1. `EnumClassRewriter.rewrite()` identifies enum entries in the static initializer [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:106-107]().
2. It "nops out" the synthetic code in the `<clinit>` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:131-134]().
3. It calls `classFile.setDumpHelper(new ClassFileDumperEnum(state, entries))` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:153-153]().
4. During the output phase, `ClassFileDumperEnum.dump()` iterates over the extracted entries to produce the standard Java enum constant list [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:94-96]().

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:43-160](), [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:79-118]()

## Context Management

CFR uses `MovableDumperContext` [src/org/benf/cfr/reader/util/output/MovableDumperContext.java:1-20]() to track the state of the current dumper, including:
- **Indent level**: How many tabs/spaces to prefix.
- **atStart**: Whether the dumper is at the beginning of a line.
- **pendingCR**: Whether a newline is queued (to avoid trailing empty lines).
- **inBlockComment**: Tracks if output is currently inside a `/* ... */` block to handle prefixing ` * ` on new lines [src/org/benf/cfr/reader/util/output/StreamDumper.java:162-164]().

**Sources:** [src/org/benf/cfr/reader/util/output/StreamDumper.java:135-174](), [src/org/benf/cfr/reader/util/output/ToStringDumper.java:119-126]()

---

# Page: Class-Specific Dumpers

# Class-Specific Dumpers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java)
- [src/org/benf/cfr/reader/entities/attributes/AttributeModule.java](src/org/benf/cfr/reader/entities/attributes/AttributeModule.java)
- [src/org/benf/cfr/reader/entities/attributes/AttributeModuleClassMain.java](src/org/benf/cfr/reader/entities/attributes/AttributeModuleClassMain.java)
- [src/org/benf/cfr/reader/entities/attributes/AttributeModulePackages.java](src/org/benf/cfr/reader/entities/attributes/AttributeModulePackages.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java](src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumper.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumper.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnnotation.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnnotation.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperModule.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperModule.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperRecord.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperRecord.java)
- [src/org/benf/cfr/reader/entities/constantpool/ConstantPoolEntry.java](src/org/benf/cfr/reader/entities/constantpool/ConstantPoolEntry.java)
- [src/org/benf/cfr/reader/entities/constantpool/ConstantPoolEntryModuleInfo.java](src/org/benf/cfr/reader/entities/constantpool/ConstantPoolEntryModuleInfo.java)
- [src/org/benf/cfr/reader/entities/constantpool/ConstantPoolEntryPackageInfo.java](src/org/benf/cfr/reader/entities/constantpool/ConstantPoolEntryPackageInfo.java)
- [src/org/benf/cfr/reader/entityfactories/ContiguousEntityFactory.java](src/org/benf/cfr/reader/entityfactories/ContiguousEntityFactory.java)

</details>



This page documents the specialized dumper implementations that generate Java source code for different class types. Each dumper handles the unique syntax and structural requirements of its corresponding Java construct type: normal classes, interfaces, annotations, records, anonymous inner classes, and enums.

For information about the overall dumper architecture and output streams, see [Dumper Architecture](#9.1). For details on enum preprocessing and static initializer analysis, see [Enum Desugaring](#9.3). For general output formatting including headers, imports, and method formatting, see [Output Formatting](#9.4).

## Dumper Interface and Selection Strategy

The `ClassFileDumper` interface defines the contract for all specialized dumpers, with a single `dump` method that accepts a `ClassFile`, an `InnerClassDumpType`, and a `Dumper` instance.

```mermaid
graph TB
    Interface["ClassFileDumper Interface"]
    InnerType["InnerClassDumpType enum<br/>NOT / INNER_CLASS / INLINE_CLASS"]
    
    Abstract["AbstractClassFileDumper<br/>Common Services"]
    
    Normal["ClassFileDumperNormal<br/>Standard Classes"]
    Interface_D["ClassFileDumperInterface<br/>Interfaces + package-info"]
    Annotation["ClassFileDumperAnnotation<br/>@interface"]
    Record["ClassFileDumperRecord<br/>Java 14+ Records"]
    Anonymous["ClassFileDumperAnonymousInner<br/>Anonymous Classes"]
    Enum["ClassFileDumperEnum<br/>Enum Classes"]
    Module["ClassFileDumperModule<br/>module-info.class"]
    
    Interface --> Abstract
    Interface --> InnerType
    
    Abstract --> Normal
    Abstract --> Interface_D
    Abstract --> Annotation
    Abstract --> Record
    Abstract --> Anonymous
    Abstract --> Enum
    Abstract --> Module
```

**Sources:** [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumper.java:1-33]()

The `InnerClassDumpType` enum distinguishes between top-level classes (`NOT`), nested member classes (`INNER_CLASS`), and inline anonymous classes (`INLINE_CLASS`). This affects whether package declarations and imports are emitted.

**Sources:** [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumper.java:9-23]()

## AbstractClassFileDumper Common Services

All specialized dumpers extend `AbstractClassFileDumper`, which provides shared functionality for common output operations:

| Method | Purpose | Implementation Notes |
|--------|---------|---------------------|
| `dumpTopHeader` | CFR version header and missing class warnings | Only shown for top-level classes if `SHOW_CFR_VERSION` enabled |
| `dumpImports` | Import statements for referenced types | Filters inner classes, java.lang types (if configured), default package types |
| `dumpImplements` | Interface implementation clause | Shared by normal classes and enums |
| `dumpPermitted` | Sealed class permitted types | Java 15+ feature |
| `dumpAnnotations` | Class-level annotations | Both visible and invisible annotations |
| `dumpMethods` | Iterate and dump methods | Respects method visibility state |
| `dumpComments` | Decompiler comments | Analysis warnings and errors |
| `getAccessFlagsString` | Filter and format access flags | Each dumper defines its own filter array |

**Sources:** [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:35-243]()

The import generation logic [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:111-198]() is particularly sophisticated:

1. Removes types that are already in the same package [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:116-119]()
2. Extracts outer classes for inner class references [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:123-132]()
3. Filters out default package types (cannot be imported) [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:139-144]()
4. Optionally removes java.lang imports via `HIDE_LANG_IMPORTS` [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:150-157]()
5. Handles static imports separately [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:181-193]()
6. Converts inner class separators (`$`) to dots (`.`) for proper syntax [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:162-165]()

## Access Flag Filtering

Each dumper defines which access flags are valid for its class type. This prevents invalid combinations like `static` on a top-level class:

```mermaid
graph LR
    subgraph "Access Flag Arrays"
        Normal["dumpableAccessFlagsClass<br/>PUBLIC, PRIVATE, PROTECTED<br/>STRICT, STATIC, FINAL<br/>ABSTRACT, SEALED, NON_SEALED"]
        Inline["dumpableAccessFlagsInlineClass<br/>Same minus STATIC"]
        Interface["dumpableAccessFlagsInterface<br/>PUBLIC, PRIVATE, PROTECTED<br/>STRICT, STATIC, FINAL<br/>SEALED, NON_SEALED"]
        Enum["dumpableAccessFlagsEnum<br/>PUBLIC, PRIVATE, PROTECTED<br/>STRICT, STATIC"]
        Annot["dumpableAccessFlagsInterface<br/>PUBLIC, PRIVATE, PROTECTED<br/>STATIC, FINAL"]
        Record["dumpableAccessFlagsClass<br/>PUBLIC, PRIVATE, PROTECTED<br/>STRICT, ABSTRACT"]
    end
```

**Sources:**
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java:15-20]()
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java:18-20]()
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:23-25]()
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnnotation.java:12-14]()
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperRecord.java:17-19]()

Note that `ClassFileDumperNormal` selects between two flag arrays based on whether the class is inline [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java:27](), removing `ACC_STATIC` for inline classes since static is invalid on local class definitions.

## ClassFileDumperNormal - Standard Classes

Handles standard Java classes with the most complete feature set. The header generation follows this structure:

```mermaid
graph TB
    Start["dumpHeader"]
    
    Access["Access Flags<br/>getAccessFlagsString"]
    Keyword["'class' keyword"]
    Identity["dumpClassIdentity<br/>Name + Generics"]
    Extends["'extends' clause<br/>Skip if Object"]
    Implements["'implements' clause"]
    Permitted["'permits' clause<br/>Sealed classes"]
    
    Start --> Access
    Access --> Keyword
    Keyword --> Identity
    Identity --> Extends
    Extends --> Implements
    Implements --> Permitted
```

The dumper explicitly checks if the superclass is `java.lang.Object` and omits the `extends` clause in that case [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java:36-39](), as this is the default superclass for all Java classes.

The body dumping sequence [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java:61-71]():
1. Fields (filtered by `shouldNotDisplay()`)
2. Methods via `dumpMethods(classFile, d, first, true)` where the last parameter indicates this is a class (not interface)
3. Named inner classes via `dumpNamedInnerClasses()`

**Sources:** [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java:1-82]()

## ClassFileDumperInterface - Interfaces and package-info

This dumper handles two distinct use cases:

### Standard Interfaces

For normal interfaces, the header format differs from classes:
- Uses `interface` keyword instead of `class` [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java:30]()
- Uses `extends` instead of `implements` for superinterfaces [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java:37]()
- No superclass (interfaces implicitly extend Object)

```mermaid
graph TB
    Check{"Is package-info?"}
    
    Standard["Standard Interface Path"]
    PackageInfo["package-info Path"]
    
    Header["Access Flags + 'interface'<br/>+ Identity"]
    Extends["'extends' clause<br/>Multiple interfaces"]
    Permitted["'permits' clause"]
    Body["Fields + Methods<br/>+ Inner Classes"]
    
    PkgAnnot["Annotations"]
    PkgDecl["Package Declaration"]
    PkgImports["Imports"]
    PkgComments["Comments"]
    
    Check -->|No| Standard
    Check -->|Yes| PackageInfo
    
    Standard --> Header
    Header --> Extends
    Extends --> Permitted
    Permitted --> Body
    
    PackageInfo --> PkgAnnot
    PkgAnnot --> PkgDecl
    PkgDecl --> PkgImports
    PkgImports --> PkgComments
```

**Sources:** [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java:26-46]()

### package-info Special Handling

The dumper detects `package-info` classes [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java:82-96]() by checking:
1. Class short name equals "package-info" [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java:84]()
2. No methods present [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java:86-87]()
3. No fields present [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java:91]()

If validation fails (has code), a decompiler comment is added: `PACKAGE_INFO_CODE` [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java:88]().

The package-info output format [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java:98-104]():
1. Top header (without package declaration initially)
2. Class-level annotations
3. Package declaration via `d.packageName()`
4. Imports
5. Decompiler comments

This unusual ordering (annotations before package) is the correct Java syntax for annotated packages.

**Sources:** [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java:1-111]()

## ClassFileDumperAnnotation - Annotation Types

Annotation types (`@interface`) are structurally similar to interfaces but use different keywords and access flags:

```mermaid
graph LR
    Header["Access Flags<br/>PUBLIC, PRIVATE, PROTECTED<br/>STATIC, FINAL"]
    Keyword["@interface keyword"]
    Identity["Class Identity"]
    Body["Fields + Methods<br/>+ Inner Classes"]
    
    Header --> Keyword
    Keyword --> Identity
    Identity --> Body
```

Key differences from interface dumper:
- Uses `@interface` keyword [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnnotation.java:24]()
- Different access flag filter (excludes `STRICT`, includes `FINAL`) [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnnotation.java:12-14]()
- No `extends` or `implements` clauses (annotations implicitly extend `java.lang.annotation.Annotation`)

The body structure is identical to interfaces: fields can exist, methods define annotation elements, and methods are dumped with `asClass=false` to indicate interface-style method signatures [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnnotation.java:50]().

**Sources:** [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnnotation.java:1-62]()

## ClassFileDumperRecord - Java 14+ Records

Records have a unique syntax where fields are declared in parentheses after the record name:

```mermaid
graph TB
    Header["Access Flags<br/>PUBLIC, PRIVATE, PROTECTED<br/>STRICT, ABSTRACT"]
    Keyword["'record' keyword"]
    Identity["Class Identity"]
    Components["(field1, field2, ...)<br/>Non-static fields only"]
    Implements["'implements' clause"]
    Body["Static fields + Methods<br/>+ Inner Classes"]
    
    Header --> Keyword
    Keyword --> Identity
    Identity --> Components
    Components --> Implements
    Implements --> Body
```

The header generation [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperRecord.java:25-44]() includes a critical filtering step:
1. Filter fields to only non-static ones [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperRecord.java:31-36]()
2. Dump each field using `f.dumpAsRecord(d, c)` [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperRecord.java:40]()
3. Static fields are dumped in the body section instead [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperRecord.java:62-68]()

This matches Java record semantics where the record components (declared in parentheses) become instance fields, while additional static fields can exist in the body.

**Sources:** [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperRecord.java:1-81]()

## ClassFileDumperAnonymousInner - Anonymous Classes

Anonymous inner classes have the most unique dumping behavior since they appear inline at their instantiation sites:

```mermaid
graph TB
    Entry["dumpWithArgs entry point"]
    Check1{"classFile == null?"}
    Check2{"canEmitClass?"}
    Check3{"isEnum?"}
    
    Error1["Print: Unavailable<br/>Anonymous Inner Class"]
    Error2["Print: invalid<br/>duplicate definition"]
    
    BaseType["Dump base type<br/>getAnonymousTypeBase"]
    Args["Constructor args<br/>Filter hidden args"]
    Body["Fields + Methods<br/>Constructor code block<br/>Inner classes"]
    
    Entry --> Check1
    Check1 -->|Yes| Error1
    Check1 -->|No| Check2
    Check2 -->|No| Error2
    Check2 -->|Yes| Check3
    Check3 -->|No| BaseType
    Check3 -->|Yes| Args
    BaseType --> Args
    Args --> Body
```

**Sources:** [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java:27-59]()

Key features:

1. **Base Type Emission**: For non-enum contexts, emits the base type (interface or superclass) that the anonymous class implements/extends [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java:46-47]()
2. **Hidden Argument Filtering**: Uses `MethodPrototype.isHiddenArg()` to filter synthetic outer-this arguments [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java:52-56]()
3. **Constructor Handling**: Constructor code is dumped as an initializer block, but only if non-empty [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java:75-84]()
4. **Duplicate Detection**: Tracks emitted classes via `d.canEmitClass()` to prevent duplicate emission when anonymous classes are expanded across multiple constructors [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java:40-43]()
5. **Whitespace Optimization**: Removes trailing newlines if the body is empty [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java:93-95]()

**Sources:** [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java:1-106]()

## ClassFileDumperEnum - Enum Classes

Enum dumpers receive preprocessed entry data from `EnumClassRewriter` (see [Enum Desugaring](#9.3)):

```mermaid
graph TB
    Constructor["ClassFileDumperEnum constructor<br/>Receives enum entries list"]
    
    Header["dumpHeader<br/>Access flags + 'enum' keyword<br/>+ implements clause"]
    
    Entries["For each enum entry:<br/>dumpEntry"]
    
    EntryDetails["Field name<br/>+ Constructor args (skip first 2)<br/>+ Anonymous body if present"]
    
    Body["Static fields (non-enum)<br/>+ Methods<br/>+ Inner classes"]
    
    Constructor --> Header
    Header --> Entries
    Entries --> EntryDetails
    EntryDetails --> Body
```

The enum entry format [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:51-76]():

1. **Simple Entries**: Just the field name if no additional constructor args [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:54-56]()
2. **Entries with Arguments**: Name followed by parenthesized args, skipping the first two synthetic arguments (name and ordinal) [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:58-64]()
3. **Anonymous Body Entries**: Uses `ConstructorInvokationAnonymousInner.dumpForEnum()` for entries with class bodies [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:66-68]()
4. **Trailing Comma/Semicolon**: Last entry gets a semicolon via `endCodeln()`, others get commas [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:71-75]()

**Type Usage Collection**: Unlike other dumpers, this one collects type usages from both the static variables and constructor invocations to ensure all referenced types are imported [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:120-126]().

**Sources:** [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:1-128]()

## ClassFileDumperModule - Java 9+ Modules

Modules are defined by the `Module` attribute and use a specific dumper to emit `module-info.java` syntax.

```mermaid
graph TB
    Start["dump module"]
    Attr["Retrieve AttributeModule"]
    Header["Module Name + Flags<br/>(open, synthetic, mandated)"]
    
    Requires["requires clauses<br/>(transitive, static)"]
    Exports["exports ... [to ...]"]
    Opens["opens ... [to ...]"]
    Uses["uses service_interface"]
    Provides["provides service_interface<br/>with implementation"]
    
    Start --> Attr
    Attr --> Header
    Header --> Requires
    Requires --> Exports
    Exports --> Opens
    Opens --> Uses
    Uses --> Provides
```

**Sources:** [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperModule.java:25-51]()

The dumper iterates through various components of the `AttributeModule`:
- **Requires**: Handles `transitive` and `static` flags, and optionally appends version comments [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperModule.java:53-81]().
- **Exports/Opens**: Supports targeted exports/opens using the `to` keyword [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperModule.java:83-112]().
- **Uses**: Lists service interfaces used by the module [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperModule.java:114-128]().
- **Provides**: Maps service interfaces to their specific implementations using `with` [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperModule.java:130-149]().

**Sources:** [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperModule.java:1-157]()

## Dumper Selection and Lifecycle

The `ClassFile` maintains a reference to its dumper via `setDumpHelper()`. The selection happens during analysis:

| Class Type | Selection Criteria | Dumper Class |
|------------|-------------------|--------------|
| Enum | `BindingSupers.containsBase(TypeConstants.ENUM)` | `ClassFileDumperEnum` (via `EnumClassRewriter`) |
| Record | `ACC_RECORD` flag or attribute present | `ClassFileDumperRecord` |
| Anonymous | `InnerClassInfo.isAnonymousClass()` | `ClassFileDumperAnonymousInner` |
| Annotation | `ACC_ANNOTATION` flag | `ClassFileDumperAnnotation` |
| Interface | `ACC_INTERFACE` flag | `ClassFileDumperInterface` |
| Module | `module-info.class` / `AttributeModule` | `ClassFileDumperModule` |
| Normal | Default | `ClassFileDumperNormal` |

The enum case is special because `EnumClassRewriter` both validates and creates the dumper [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:153](). If validation fails, the dumper is not set and the class falls back to `ClassFileDumperNormal`.

**Sources:**
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:45-60]()
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:153]()

---

# Page: Enum Desugaring

# Enum Desugaring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/J14ClassObjectRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/J14ClassObjectRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/StaticLifter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/StaticLifter.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java](src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumper.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumper.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnnotation.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnnotation.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperRecord.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperRecord.java)

</details>



## Purpose and Scope

Enum Desugaring is the process of analyzing Java enum classes from their compiled bytecode representation and reconstructing clean enum source code. Java compilers transform enum declarations into complex bytecode structures with synthetic methods, static initializers, and special constructor signatures. This system reverses that transformation to produce readable enum source code.

This document covers:
- Detection and validation of enum classes
- Analysis of static initializers to extract enum entries
- Hiding of compiler-generated synthetic members
- Constructor rewriting to remove hidden parameters
- Specialized output generation for enum declarations

For general class output handling, see [9.1](). For anonymous inner class handling within enums, see [10.4]().

## Enum Bytecode Structure

Java compilers transform enum declarations into specialized class structures. Understanding this transformation is essential for proper desugaring.

### Compiled Enum Characteristics

```mermaid
graph TB
    subgraph "Source Code"
        SourceEnum["enum Color {<br/>RED, GREEN, BLUE<br/>}"]
    end
    
    subgraph "Bytecode Structure"
        EnumClass["class Color extends Enum"]
        StaticInit["&lt;clinit&gt; static initializer"]
        EnumFields["Static final fields:<br/>RED, GREEN, BLUE"]
        ValuesArray["Static $VALUES array"]
        ValueOf["Static valueOf(String)"]
        Values["Static values()"]
        Constructor["Constructor(String, int)"]
    end
    
    SourceEnum -->|"Compiler"| EnumClass
    EnumClass --> StaticInit
    EnumClass --> EnumFields
    EnumClass --> ValuesArray
    EnumClass --> ValueOf
    EnumClass --> Values
    EnumClass --> Constructor
    
    StaticInit -->|"Initializes"| EnumFields
    StaticInit -->|"Populates"| ValuesArray
```

**Key Bytecode Elements:**

| Element | Purpose | Desugaring Action |
|---------|---------|-------------------|
| `extends java.lang.Enum` | Base enum type | Verify, remove from output |
| Static `<clinit>` | Initializes enum entries | Parse, extract entries, hide |
| `valueOf(String)` | Name lookup method | Hide (synthetic) |
| `values()` | Returns all entries | Hide (synthetic) |
| `$VALUES` array | Stores enum instances | Hide (synthetic) |
| Constructor | Creates enum instances | Remove first 2 parameters (name, ordinal) |
| Enum entry fields | Actual enum constants | Extract and display as enum entries |

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:45-60](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:88-103]()

## Analysis Phase: EnumClassRewriter

The `EnumClassRewriter` class orchestrates the enum desugaring process. It is invoked from the broader class analysis pipeline when a class extending `java.lang.Enum` is detected.

### Entry Point and Detection

```mermaid
graph LR
    ClassFile["ClassFile"]
    DCCommonState["DCCommonState<br/>(contains Options)"]
    RewriteEnumClass["EnumClassRewriter.rewriteEnumClass()"]
    CheckSuper{"extends<br/>TypeConstants.ENUM?"}
    CheckOption{"ENUM_SUGAR<br/>option enabled?"}
    EnumRewriter["EnumClassRewriter<br/>instance"]
    Rewrite["rewrite()"]
    
    ClassFile --> RewriteEnumClass
    DCCommonState --> RewriteEnumClass
    RewriteEnumClass --> CheckOption
    CheckOption -->|"No"| Return["Return (no rewrite)"]
    CheckOption -->|"Yes"| CheckSuper
    CheckSuper -->|"No"| Return
    CheckSuper -->|"Yes"| EnumRewriter
    EnumRewriter --> Rewrite
```

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:45-60]()

The entry point is `EnumClassRewriter.rewriteEnumClass()` which:
1. Checks the `ENUM_SUGAR` option in `OptionsImpl` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:49]()
2. Verifies the class extends `java.lang.Enum` via `BindingSupers` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:52]()
3. Creates an `EnumClassRewriter` instance [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:56]()
4. Invokes the `rewrite()` method [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:57]()

### Static Initializer Analysis

The core analysis happens in `analyseStaticMethod()`, which uses pattern matching to identify enum entries in the `<clinit>` static initializer.

```mermaid
graph TB
    StaticInit["Static Initializer Method<br/>&lt;clinit&gt;"]
    Linearize["linearizeStatementsInto()<br/>Flatten to list"]
    FilterComments["Filter StructuredComments"]
    WildcardMatcher["WildcardMatch wcm<br/>Pattern matcher"]
    
    subgraph "Pattern Matching"
        BeginBlock["BeginBlock"]
        KleeneStar["KleeneStar<br/>(0 or more)"]
        EnumEntry["StructuredAssignment<br/>FIELD = new EnumType(...)"]
        AnonEntry["StructuredAssignment<br/>FIELD = new EnumType$1(...)"]
        ValuesArray["StructuredAssignment<br/>$VALUES = {...}"]
    end
    
    MatchIterator["MatchIterator"]
    Collector["EnumInitMatchCollector"]
    Validate["isValid()<br/>Verify all fields match"]
    
    StaticInit --> Linearize
    Linearize --> FilterComments
    FilterComments --> WildcardMatcher
    WildcardMatcher --> BeginBlock
    BeginBlock --> KleeneStar
    KleeneStar --> EnumEntry
    KleeneStar --> AnonEntry
    KleeneStar --> ValuesArray
    ValuesArray --> MatchIterator
    MatchIterator --> Collector
    Collector --> Validate
```

**Pattern Matching Details:**

The matcher expects this sequence in the static initializer:
1. `BeginBlock` - Start of the block [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:221]()
2. `KleeneStar` - Zero or more enum entry assignments [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:222]():
   - `StructuredAssignment` matching `FIELD = new EnumType(name, ordinal, ...args)` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:225-237]()
   - OR `StructuredAssignment` matching `FIELD = new EnumType$N(name, ordinal, ...args)` for anonymous inner enums [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:239-241]()
3. One of three patterns for the values array:
   - `$VALUES = new EnumType[] {ENTRY1, ENTRY2, ...}` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:244]()
   - `$VALUES = $values()` (Java 15+ helper method pattern) [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:245]()
   - `$VALUES = new EnumType[0]` (empty enum) [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:246]()

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:218-260]()

### EnumInitMatchCollector

The `EnumInitMatchCollector` class collects matched entries and validates the enum structure.

```mermaid
graph TB
    Collector["EnumInitMatchCollector"]
    EntryMap["Map&lt;StaticVariable,<br/>MatchedEnumEntry&gt;<br/>entryMap"]
    MatchedArray["MatchedArrayData<br/>matchedArray"]
    HideFields["List&lt;ClassFileField&gt;<br/>matchedHideTheseFields"]
    
    CollectEntry["collectStatement('entry')"]
    CollectDerived["collectStatement('entryderived')"]
    CollectValues["collectStatement('values')"]
    
    IsValid["isValid()"]
    CheckFields["Verify all ACC_ENUM<br/>ACC_STATIC fields present"]
    CheckArray["Verify array matches<br/>entry map"]
    CheckValuesField["Verify $VALUES field<br/>exists"]
    
    Collector --> EntryMap
    Collector --> MatchedArray
    Collector --> HideFields
    
    CollectEntry --> EntryMap
    CollectDerived --> EntryMap
    CollectValues --> MatchedArray
    
    IsValid --> CheckFields
    IsValid --> CheckArray
    IsValid --> CheckValuesField
```

The validation logic in `isValid()` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:304-414]():
- Iterates all `ClassFileField` instances [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:314]()
- For each field with `ACC_STATIC` and `ACC_ENUM` flags, verifies it exists in `entryMap` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:316-321]()
- Verifies the `$VALUES` array contains exactly the same entries as `entryMap` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:346-370]()
- Locates the `$VALUES` field by name and marks it for hiding [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:400-407]()

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:304-414]()

### Synthetic Member Hiding

After successful analysis, the rewriter hides synthetic members that should not appear in the output:

```mermaid
graph TB
    HideMembers["Hide Synthetic Members"]
    
    ValueOf["valueOf(String) method<br/>hideSynthetic()"]
    Values["values() method<br/>hideSynthetic()"]
    EnumFields["Enum entry fields<br/>markHidden()"]
    ValuesField["$VALUES field<br/>markHidden()"]
    DollarValues["$values() helper<br/>hideSynthetic()"]
    
    NopOut["Nop Out Statements"]
    EntryAssignments["Entry assignment<br/>statements"]
    ArrayAssignment["$VALUES assignment<br/>statement"]
    
    HideMembers --> ValueOf
    HideMembers --> Values
    HideMembers --> EnumFields
    HideMembers --> ValuesField
    HideMembers --> DollarValues
    
    HideMembers --> NopOut
    NopOut --> EntryAssignments
    NopOut --> ArrayAssignment
```

The hiding process:
1. Locate `valueOf` and `values` methods via `getMethodByName()` and call `hideSynthetic()` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:112-121]()
2. Mark all matched enum entry fields as hidden via `markHidden()` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:122-124]()
3. Mark the `$VALUES` field as hidden [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:110]()
4. For Java 15+ enums, hide the `$values()` helper method [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:135-138]()
5. Call `nopOut()` on all matched statements to remove them from the static initializer [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:131-134]()

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:110-138]()

### Constructor Rewriting

Enum constructors receive hidden `name` and `ordinal` parameters. The rewriter removes references to the superclass constructor call.

```mermaid
graph TB
    GetConstructors["classFile.getConstructors()"]
    EnumSuperRewriter["EnumSuperRewriter"]
    IterateConstructors["For each constructor"]
    RewriteAnalysis["enumSuperRewriter.rewrite(<br/>constructor.getAnalysis())"]
    RemoveSuper["Remove super(name, ordinal)<br/>call from constructor body"]
    
    GetConstructors --> IterateConstructors
    IterateConstructors --> EnumSuperRewriter
    EnumSuperRewriter --> RewriteAnalysis
    RewriteAnalysis --> RemoveSuper
```

The `EnumSuperRewriter` processes each constructor's `Op04StructuredStatement` analysis and removes the `super(name, ordinal)` call [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:143-147](). This allows the constructor to be displayed without the synthetic parameters.

For anonymous inner enum entries, `EnumAllSuperRewriter` is used instead to handle the different super call pattern [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:80-86]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:143-147](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:80-86]()

### Enum Member Renaming

The rewriter optionally renames enum entries to match their declared name (first constructor argument) rather than the field name.

```mermaid
graph TB
    CheckOption{"RENAME_ENUM_MEMBERS<br/>option?"}
    CollectFieldNames["Collect existing field names"]
    IterateEntries["For each enum entry"]
    GetExpectedName["Extract name from<br/>constructor arg[0]"]
    CheckIllegal{"Is expectedName<br/>legal identifier?"}
    CheckConflict{"Does name<br/>conflict?"}
    PerformRename["sv.getClassFileField()<br/>.overrideName(newName)"]
    AddComment["classFile.addComment<br/>about failed rename"]
    
    CheckOption -->|"Yes"| CollectFieldNames
    CheckOption -->|"No"| End["End"]
    CollectFieldNames --> IterateEntries
    IterateEntries --> GetExpectedName
    GetExpectedName --> CheckIllegal
    CheckIllegal -->|"Illegal"| IterateEntries
    CheckIllegal -->|"Legal"| CheckConflict
    CheckConflict -->|"Conflict"| AddComment
    CheckConflict -->|"No conflict"| PerformRename
    AddComment --> IterateEntries
    PerformRename --> IterateEntries
```

The renaming logic [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:159-209]():
1. Checks the `RENAME_ENUM_MEMBERS` option [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:159]()
2. Collects all existing field names to detect conflicts [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:161-163]()
3. For each enum entry, extracts the expected name from the first constructor argument [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:174-180]()
4. If the field name differs and the expected name is legal, attempts rename [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:191-193]()
5. Updates the `ClassFileField` via `overrideName()` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:198]()
6. Adds a comment if rename fails due to conflicts [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:203]()

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:159-209]()

### Setting the Dump Helper

After successful analysis, the rewriter configures the `ClassFile` to use the specialized enum dumper:

```java
List<Pair<StaticVariable, AbstractConstructorInvokation>> entries = ...;
classFile.setDumpHelper(new ClassFileDumperEnum(state, entries));
```

This `ClassFileDumperEnum` instance stores the extracted enum entries and is used during the output generation phase [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:153]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:149-153]()

## Output Phase: ClassFileDumperEnum

The `ClassFileDumperEnum` class generates the final enum source code using the entries extracted during analysis.

### ClassFileDumper Hierarchy

```mermaid
graph TB
    Interface["ClassFileDumper<br/>(interface)"]
    Abstract["AbstractClassFileDumper<br/>(abstract base)"]
    Normal["ClassFileDumperNormal"]
    Enum["ClassFileDumperEnum"]
    Interface2["ClassFileDumperInterface"]
    Annotation["ClassFileDumperAnnotation"]
    Record["ClassFileDumperRecord"]
    Anonymous["ClassFileDumperAnonymousInner"]
    
    Interface --> Abstract
    Abstract --> Normal
    Abstract --> Enum
    Abstract --> Interface2
    Abstract --> Annotation
    Abstract --> Record
    Abstract --> Anonymous
```

`ClassFileDumperEnum` extends `AbstractClassFileDumper` [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:22]() and overrides:
- `dump()` - Main entry point for generating output [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:79]()
- `collectTypeUsages()` - Collects type references for import generation [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:121]()

Sources: [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:22-32]()

### Dump Method Structure

```mermaid
graph TB
    DumpMethod["dump(ClassFile, InnerClassDumpType, Dumper)"]
    CheckInner{"isInnerClass()?"}
    DumpTopHeader["dumpTopHeader()<br/>Package, CFR version"]
    DumpImports["dumpImports()<br/>Import statements"]
    DumpComments["dumpComments()<br/>Decompiler comments"]
    DumpAnnotations["dumpAnnotations()<br/>Class annotations"]
    DumpHeader["dumpHeader()<br/>enum declaration"]
    OpenBrace["d.separator('{')"]
    DumpEntries["For each entry:<br/>dumpEntry()"]
    DumpFields["Dump visible fields"]
    DumpMethods["Dump visible methods"]
    DumpInnerClasses["dumpNamedInnerClasses()"]
    CloseBrace["d.print('}')"]
    
    DumpMethod --> CheckInner
    CheckInner -->|"No"| DumpTopHeader
    CheckInner -->|"Yes"| DumpComments
    DumpTopHeader --> DumpImports
    DumpImports --> DumpComments
    DumpComments --> DumpAnnotations
    DumpAnnotations --> DumpHeader
    DumpHeader --> OpenBrace
    OpenBrace --> DumpEntries
    DumpEntries --> DumpFields
    DumpFields --> DumpMethods
    DumpMethods --> DumpInnerClasses
    DumpInnerClasses --> CloseBrace
```

Sources: [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:78-118]()

### Enum Header Generation

The `dumpHeader()` method generates the enum declaration line [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:34-49]():

```mermaid
graph LR
    AccessFlags["getAccessFlagsString()<br/>public, private, etc."]
    EnumKeyword["d.print('enum ')"]
    ClassName["d.dump(classType)"]
    Implements["dumpImplements()<br/>if interfaces present"]
    
    AccessFlags --> EnumKeyword
    EnumKeyword --> ClassName
    ClassName --> Implements
```

**Access Flags for Enums:**

```java
private static final AccessFlag[] dumpableAccessFlagsEnum = new AccessFlag[]{
    AccessFlag.ACC_PUBLIC, AccessFlag.ACC_PRIVATE, AccessFlag.ACC_PROTECTED, 
    AccessFlag.ACC_STRICT, AccessFlag.ACC_STATIC
};
```

Note that `ACC_FINAL` and `ACC_ABSTRACT` are excluded because all enums are implicitly final (except those with abstract methods, which are handled specially) [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:23-25]().

Sources: [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:23-49]()

### Enum Entry Dumping

The `dumpEntry()` method formats individual enum entries [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:51-76]():

```mermaid
graph TB
    Entry["Pair&lt;StaticVariable,<br/>AbstractConstructorInvokation&gt;"]
    FieldName["d.fieldName(name, classType)"]
    CheckType{"Constructor type?"}
    
    subgraph "ConstructorInvokationSimple"
        CheckArgs{"args.size() > 2?"}
        DumpArgs["Dump args[2..n]<br/>(skip name, ordinal)"]
    end
    
    subgraph "ConstructorInvokationAnonymousInner"
        DumpForEnum["dumpForEnum()<br/>Inline anonymous class body"]
    end
    
    LastCheck{"Last entry?"}
    Semicolon["d.endCodeln()"]
    Comma["d.print(',')"]
    
    Entry --> FieldName
    FieldName --> CheckType
    CheckType -->|"Simple"| CheckArgs
    CheckType -->|"Anonymous"| DumpForEnum
    CheckArgs -->|"Yes"| DumpArgs
    CheckArgs -->|"No"| LastCheck
    DumpArgs --> LastCheck
    DumpForEnum --> LastCheck
    LastCheck -->|"Yes"| Semicolon
    LastCheck -->|"No"| Comma
```

**Entry Output Examples:**

| Constructor Type | Output Format |
|------------------|---------------|
| No-arg constructor | `RED` |
| Constructor with args | `RED(255, 0, 0)` |
| Anonymous inner enum | `RED { ... }` with overridden methods |

Note that the first two arguments (name and ordinal) are always skipped because they are synthetic [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:60]().

Sources: [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:51-76]()

### Type Usage Collection

The `collectTypeUsages()` method ensures all types referenced in enum entries are properly tracked for import generation:

```java
@Override
public void collectTypeUsages(TypeUsageCollector collector) {
    for (Pair<StaticVariable, AbstractConstructorInvokation> entry : entries) {
        collector.collectFrom(entry.getFirst());
        collector.collectFrom(entry.getSecond());
    }
}
```

This collects types from:
- `StaticVariable` - The enum entry field's type [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:123]()
- `AbstractConstructorInvokation` - Types in constructor arguments [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:124]()

Sources: [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:120-126]()

## Integration with Output System

### Selection of ClassFileDumperEnum

The `ClassFile` selects which dumper to use based on its type. For enums, this is set during the `EnumClassRewriter.rewrite()` process.

```mermaid
graph TB
    ClassFile["ClassFile"]
    SetDumpHelper["setDumpHelper()<br/>called by EnumClassRewriter"]
    DumpHelperField["ClassFileDumper dumpHelper<br/>(field)"]
    GetDumpHelper["dumpHelper property<br/>(lazy initialization)"]
    SelectDumper{"Dumper type?"}
    
    EnumDumper["ClassFileDumperEnum<br/>(if set by rewriter)"]
    NormalDumper["ClassFileDumperNormal<br/>(default)"]
    InterfaceDumper["ClassFileDumperInterface"]
    OtherDumpers["Other dumpers..."]
    
    ClassFile --> SetDumpHelper
    SetDumpHelper --> DumpHelperField
    DumpHelperField --> GetDumpHelper
    GetDumpHelper --> SelectDumper
    SelectDumper --> EnumDumper
    SelectDumper --> NormalDumper
    SelectDumper --> InterfaceDumper
    SelectDumper --> OtherDumpers
```

The dumper selection flow:
1. `ClassFile` initially has no `dumpHelper` set.
2. During analysis, `EnumClassRewriter.rewrite()` calls `classFile.setDumpHelper(new ClassFileDumperEnum(...))` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:153]().
3. When output is generated, `ClassFile.dumpHelper` returns the `ClassFileDumperEnum` instance.
4. The `dump()` method is invoked on this dumper.

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:153]()

### Output Flow

```mermaid
graph TB
    Driver["Driver.doClass()"]
    ClassFile["ClassFile.dump()"]
    GetDumpHelper["classFile.dumpHelper<br/>property"]
    DumperFactory["DumperFactory<br/>createDumper()"]
    Dumper["Dumper instance<br/>(output stream wrapper)"]
    ClassFileDumperEnum["ClassFileDumperEnum.dump()"]
    DumpTopHeader["dumpTopHeader()"]
    DumpImports["dumpImports()"]
    DumpBody["Dump enum entries,<br/>fields, methods"]
    OutputFile["File or String output"]
    
    Driver --> ClassFile
    ClassFile --> GetDumpHelper
    GetDumpHelper --> DumperFactory
    DumperFactory --> Dumper
    Dumper --> ClassFileDumperEnum
    ClassFileDumperEnum --> DumpTopHeader
    DumpTopHeader --> DumpImports
    DumpImports --> DumpBody
    DumpBody --> OutputFile
```

Sources: [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:54-93](), [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:78-118]()

## Configuration Options

The enum desugaring system respects several configuration options from `OptionsImpl`:

| Option | Type | Default | Effect |
|--------|------|---------|--------|
| `ENUM_SUGAR` | Boolean | `true` | Enable/disable enum desugaring entirely [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:49]() |
| `RENAME_ENUM_MEMBERS` | Boolean | `false` | Rename enum fields to match constructor name argument [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:159]() |
| `DECOMPILER_COMMENTS` | Boolean | `true` | Show comments about decompilation issues [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:65]() |
| `SHOW_CFR_VERSION` | Boolean | `true` | Include CFR version in header [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:58]() |

**Option Interaction:**

- If `ENUM_SUGAR` is disabled, enum classes are dumped as normal classes.
- If analysis fails, the enum is dumped as a normal class with all synthetic members visible.
- `RENAME_ENUM_MEMBERS` only affects output if the field name differs from the constructor argument [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:191]().
- For derived enum classes (anonymous inner enums within enums), only `EnumAllSuperRewriter` is applied, not full desugaring [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:80-86]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:45-60](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:159-209]()

## Handling Edge Cases

### Anonymous Inner Enum Entries

Enum entries can declare anonymous inner classes that override methods. These are detected via the `ConstructorInvokationAnonymousInner` pattern and dumped using the `dumpForEnum()` method [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:66-68]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:239-241](), [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:66-68]()

### Empty Enums

Empty enums (with no entries) are valid Java and have special bytecode patterns. The pattern matcher handles this via the `noValues` pattern matching `$VALUES = new EnumType[0]` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:246]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:246](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:337-338]()

### Java 15+ Helper Method Pattern

Java 15+ compilers may extract the values array initialization into a separate `$values()` helper method. The pattern matcher detects this via the `values15` pattern matching `$VALUES = $values()` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:245]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:245](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:420-449]()

### Failed Analysis Recovery

If enum analysis fails at any stage, the system falls back gracefully [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:57-59](). The `removeAllRemainingSupers()` method applies `EnumAllSuperRewriter` to remove the `super()` call from constructors in derived enum classes [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:80-86]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:57-59](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:80-86]()

---

# Page: Output Formatting

# Output Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/RecordRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/RecordRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/RetroLambdaRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/RetroLambdaRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/ScopeHidingVariableRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/ScopeHidingVariableRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/AbstractMatchResultIterator.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/matchutil/AbstractMatchResultIterator.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/rewriters/AbstractExpressionRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/parse/rewriters/AbstractExpressionRewriter.java)
- [src/org/benf/cfr/reader/entities/annotations/AnnotationTableEntry.java](src/org/benf/cfr/reader/entities/annotations/AnnotationTableEntry.java)
- [src/org/benf/cfr/reader/entities/annotations/ElementValue.java](src/org/benf/cfr/reader/entities/annotations/ElementValue.java)
- [src/org/benf/cfr/reader/entities/annotations/ElementValueAnnotation.java](src/org/benf/cfr/reader/entities/annotations/ElementValueAnnotation.java)
- [src/org/benf/cfr/reader/entities/annotations/ElementValueArray.java](src/org/benf/cfr/reader/entities/annotations/ElementValueArray.java)
- [src/org/benf/cfr/reader/entities/annotations/ElementValueClass.java](src/org/benf/cfr/reader/entities/annotations/ElementValueClass.java)
- [src/org/benf/cfr/reader/entities/annotations/ElementValueConst.java](src/org/benf/cfr/reader/entities/annotations/ElementValueConst.java)
- [src/org/benf/cfr/reader/entities/annotations/ElementValueEnum.java](src/org/benf/cfr/reader/entities/annotations/ElementValueEnum.java)
- [src/org/benf/cfr/reader/entities/attributes/AttributeAnnotations.java](src/org/benf/cfr/reader/entities/attributes/AttributeAnnotations.java)
- [src/org/benf/cfr/reader/entities/attributes/AttributeMap.java](src/org/benf/cfr/reader/entities/attributes/AttributeMap.java)
- [src/org/benf/cfr/reader/entities/attributes/AttributeRecord.java](src/org/benf/cfr/reader/entities/attributes/AttributeRecord.java)
- [src/org/benf/cfr/reader/entities/attributes/TypeAnnotationEntryValue.java](src/org/benf/cfr/reader/entities/attributes/TypeAnnotationEntryValue.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java](src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumper.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumper.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnnotation.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnnotation.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java)
- [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperRecord.java](src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperRecord.java)
- [src/org/benf/cfr/reader/util/MiscUtils.java](src/org/benf/cfr/reader/util/MiscUtils.java)
- [src/org/benf/cfr/reader/util/collections/Functional.java](src/org/benf/cfr/reader/util/collections/Functional.java)
- [src/org/benf/cfr/reader/util/output/IllegalIdentifierReplacement.java](src/org/benf/cfr/reader/util/output/IllegalIdentifierReplacement.java)

</details>



## Purpose and Scope

This page documents how CFR formats the final Java source code output, focusing on the common formatting infrastructure shared across all dumper implementations. This includes header generation with version information and package declarations, import statement management with filtering and sorting logic, annotation dumping, method and field iteration, and access flag formatting.

For information about the dumper architecture and how different dumper types are selected, see [Dumper Architecture](#9.1). For class-specific dumping strategies (enums, interfaces, records, etc.), see [Class-Specific Dumpers](#9.2). For enum-specific preprocessing before formatting, see [Enum Desugaring](#9.3).

## Output Formatting Pipeline

The output formatting process follows a consistent sequence across all dumper types, with specialized dumpers overriding specific steps as needed.

```mermaid
graph TB
    Start["ClassFileDumper.dump()"]
    
    TopHeader["dumpTopHeader()<br/>CFR header + package"]
    Imports["dumpImports()<br/>Import collection/filtering"]
    Comments["dumpComments()<br/>DecompilerComments"]
    Annotations["dumpAnnotations()<br/>Class annotations"]
    ClassHeader["dumpHeader()<br/>Class-specific header"]
    
    Body["Class Body"]
    Fields["dumpFields()<br/>Iterate fields"]
    Methods["dumpMethods()<br/>Iterate methods"]
    InnerClasses["dumpNamedInnerClasses()"]
    
    Start --> TopHeader
    TopHeader --> Imports
    Imports --> Comments
    Comments --> Annotations
    Annotations --> ClassHeader
    ClassHeader --> Body
    
    Body --> Fields
    Fields --> Methods
    Methods --> InnerClasses
```

**Formatting Sequence**

Each dumper follows this standard sequence defined in `AbstractClassFileDumper`:

1.  **Top Header**: CFR version, package declaration, and "could not load" warnings [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:54-93]().
2.  **Imports**: Sorted type imports and static imports [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:111-198]().
3.  **Comments**: Decompiler warnings and analysis notes [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:229-233]().
4.  **Annotations**: Class-level annotations [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:235-241]().
5.  **Class Header**: Access flags, class/interface/enum keyword, signature, extends/implements.
6.  **Class Body**: Fields, methods, and inner classes.

Sources: [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:35-242](), [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java:48-76]()

## Header Generation

The `dumpTopHeader()` method generates the file header, including CFR identification, version information, package declaration, and diagnostic warnings.

```mermaid
graph LR
    dumpTopHeader["AbstractClassFileDumper.dumpTopHeader()"]
    
    Header["CFR Header<br/>+ Version"]
    CouldNotLoad["Could Not Load<br/>Warning List"]
    Package["Package Declaration"]
    
    Options["OptionsImpl"]
    TypeUsage["TypeUsageInformation"]
    
    dumpTopHeader --> Header
    Header --> CouldNotLoad
    CouldNotLoad --> Package
    
    Options -.controls.-> Header
    TypeUsage -.provides.-> CouldNotLoad
```

**Header Components**

1.  **CFR Header**: Always starts with `MiscConstants.CFR_HEADER_BRA` (the CFR banner comment) [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:57]().
2.  **Version Info**: Optionally includes `CfrVersionInfo.VERSION_INFO` if `SHOW_CFR_VERSION` is enabled [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:58-61]().
3.  **Could Not Load Warnings**: When `DECOMPILER_COMMENTS` is enabled, lists all types referenced but not successfully loaded [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:65-87]().
4.  **Package Declaration**: Output via `d.packageName()` if `showPackage` is true [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:90-92]().

The header is output as a block comment using `d.beginBlockComment(false)` and `d.endBlockComment()` [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:63-88]().

Sources: [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:54-93]()

## Import Management

The `dumpImports()` method implements sophisticated import collection, filtering, and formatting logic.

```mermaid
graph TB
    GetAll["TypeUsageInformation<br/>.getShortenedClassTypes()"]
    
    Remove1["Remove Class's<br/>Own Types"]
    Remove2["Remove Inner Classes<br/>(add outer instead)"]
    Remove3["Remove Default<br/>Package Types"]
    
    Filter1["Filter java.lang<br/>(if HIDE_LANG_IMPORTS)"]
    
    Sort["Sort Alphabetically"]
    Output["Output import statements"]
    
    StaticImports["Get Static Imports"]
    SortStatic["Sort Static Imports"]
    OutputStatic["Output static imports"]
    
    GetAll --> Remove1
    Remove1 --> Remove2
    Remove2 --> Remove3
    Remove3 --> Filter1
    Filter1 --> Sort
    Sort --> Output
    
    Output --> StaticImports
    StaticImports --> SortStatic
    SortStatic --> OutputStatic
```

**Import Filtering Process**

The system applies multiple filtering passes to determine which types should be imported:

1.  **Remove Class's Own Types**: Types defined in the class being dumped are removed [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:116-119]().
2.  **Inner Class Handling**: For inner class types, the system removes the inner class but adds its transitive outer class via `InnerClassInfoUtils.getTransitiveOuterClass()` [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:123-132]().
3.  **Default Package Filtering**: Types in the default package (`""`) are removed as they cannot be imported [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:139-144]().
4.  **java.lang Suppression**: If `HIDE_LANG_IMPORTS` is enabled, types in the `java.lang` package are filtered out [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:150-157]().

**Name Resolution for Output**

When generating import statements, the system uses `IllegalIdentifierDump.Factory.getOrNull(options)` to handle illegal identifiers [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:147](). Inner class separator characters (`$`) are converted to dots (`.`) for valid Java syntax [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:164]().

Sources: [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:111-198](), [src/org/benf/cfr/reader/util/output/IllegalIdentifierReplacement.java:9-105]()

## Annotation Dumping

Annotations are extracted from class attributes and dumped at the class level.

**Annotation Attribute Processing**

The `dumpAnnotations()` method retrieves `AttributeRuntimeVisibleAnnotations` and `AttributeRuntimeInvisibleAnnotations` from the class's `AttributeMap` [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:236-237]().

Individual annotations are represented by `AnnotationTableEntry` [src/org/benf/cfr/reader/entities/annotations/AnnotationTableEntry.java:12](). During dumping:
-   The `@` symbol is printed, followed by the class type [src/org/benf/cfr/reader/entities/annotations/AnnotationTableEntry.java:36]().
-   If parameters exist in the `elementValueMap`, they are output in parentheses as `key=value` pairs [src/org/benf/cfr/reader/entities/annotations/AnnotationTableEntry.java:37-46]().

Sources: [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:235-241](), [src/org/benf/cfr/reader/entities/attributes/AttributeAnnotations.java:18-84](), [src/org/benf/cfr/reader/entities/annotations/AnnotationTableEntry.java:35-48]()

## Method and Field Formatting

The `dumpMethods()` method handles the output of both regular methods and synthetic "fake" methods generated by the decompiler.

**Method Iteration Strategy**

1.  **Visibility Check**: Only methods with `Method.Visibility.Visible` are output [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:204-206]().
2.  **Regular Methods**: Iterates through `classFile.getMethods()` and calls `method.dump(d, asClass)` [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:201-211]().
3.  **Fake Methods**: CFR may create `FakeMethod` instances to represent constructs like synthetic bridges or lambda bodies. These are retrieved via `classFile.getMethodFakes()` and dumped with `fakeMethod.dump(d)` [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:217-224]().

**Field Formatting**

Fields are dumped by iterating through `classFile.getFields()`. If `field.shouldNotDisplay()` is false, the field is output via `field.dump(d, classFile)` [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java:63-69]().

Sources: [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:200-227](), [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java:63-70]()

## Access Flag Formatting

Each dumper type defines which access flags are relevant for its context using static arrays like `dumpableAccessFlagsClass` or `dumpableAccessFlagsEnum`.

| Dumper Type | Access Flags Array |
| :--- | :--- |
| **Normal Class** | `ACC_PUBLIC`, `ACC_PRIVATE`, `ACC_PROTECTED`, `ACC_STRICT`, `ACC_STATIC`, `ACC_FINAL`, `ACC_ABSTRACT`, `ACC_FAKE_SEALED`, `ACC_FAKE_NON_SEALED` |
| **Interface** | `ACC_PUBLIC`, `ACC_PRIVATE`, `ACC_PROTECTED`, `ACC_STRICT`, `ACC_STATIC`, `ACC_FINAL`, `ACC_FAKE_SEALED`, `ACC_FAKE_NON_SEALED` |
| **Enum** | `ACC_PUBLIC`, `ACC_PRIVATE`, `ACC_PROTECTED`, `ACC_STRICT`, `ACC_STATIC` |
| **Annotation** | `ACC_PUBLIC`, `ACC_PRIVATE`, `ACC_PROTECTED`, `ACC_STATIC`, `ACC_FINAL` |

The `getAccessFlagsString()` utility [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:37-44]() iterates through the provided array and checks if the `Set<AccessFlag>` contains the flag, ensuring a deterministic output order.

Sources: [src/org/benf/cfr/reader/entities/classfilehelpers/AbstractClassFileDumper.java:37-44](), [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperNormal.java:15-20](), [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:23-25](), [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperInterface.java:18-20](), [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnnotation.java:12-14]()

## Class-Specific Formatting Details

**Enum Formatting**
The `ClassFileDumperEnum` handles the specific syntax of enums, including the entry list.
-   Entries are dumped via `dumpEntry()`, which prints the field name and any constructor arguments [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:51-76]().
-   Synthetic methods like `values()` and `valueOf()` are hidden [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/EnumClassRewriter.java:120-121]().

**Anonymous Inner Classes**
`ClassFileDumperAnonymousInner` handles the inline definition of anonymous classes.
-   It determines the base type via `ClassFile.getAnonymousTypeBase(classFile)` [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java:46]().
-   Constructor arguments are output, filtering out hidden arguments (like outer `this` references) [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java:52-58]().

**Record Formatting**
`RecordRewriter` identifies classes extending `java.lang.Record` and transforms them.
-   It verifies canonical constructors and component accessors [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/RecordRewriter.java:58-130]().
-   `ClassFileDumperRecord` is then used to dump the record header with components.

Sources: [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperEnum.java:22-127](), [src/org/benf/cfr/reader/entities/classfilehelpers/ClassFileDumperAnonymousInner.java:16-105](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/RecordRewriter.java:53-138]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/Driver.java](src/org/benf/cfr/reader/Driver.java)
- [src/org/benf/cfr/reader/Main.java](src/org/benf/cfr/reader/Main.java)
- [src/org/benf/cfr/reader/PluginRunner.java](src/org/benf/cfr/reader/PluginRunner.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/ControlFlowIntDiv0Exception.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/ControlFlowIntDiv0Exception.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/ControlFlowNullException.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/ControlFlowNullException.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/ControlFlowNumericObf.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/ControlFlowNumericObf.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/Op02Obf.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/Op02Obf.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/SimpleControlFlowBase.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/SimpleControlFlowBase.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op03obf/Op03Obf.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op03obf/Op03Obf.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/Op02RedundantStoreRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/Op02RedundantStoreRewriter.java)
- [src/org/benf/cfr/reader/state/ClassFileRelocator.java](src/org/benf/cfr/reader/state/ClassFileRelocator.java)
- [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java](src/org/benf/cfr/reader/state/ClassFileSourceImpl.java)
- [src/org/benf/cfr/reader/state/DCCommonState.java](src/org/benf/cfr/reader/state/DCCommonState.java)
- [src/org/benf/cfr/reader/util/MiscConstants.java](src/org/benf/cfr/reader/util/MiscConstants.java)
- [src/org/benf/cfr/reader/util/getopt/GetOptSinkFactory.java](src/org/benf/cfr/reader/util/getopt/GetOptSinkFactory.java)
- [src/org/benf/cfr/reader/util/getopt/MutableOptions.java](src/org/benf/cfr/reader/util/getopt/MutableOptions.java)
- [src/org/benf/cfr/reader/util/getopt/Options.java](src/org/benf/cfr/reader/util/getopt/Options.java)
- [src/org/benf/cfr/reader/util/output/DumperFactory.java](src/org/benf/cfr/reader/util/output/DumperFactory.java)

</details>



This page documents specialized features and edge case handling in CFR that go beyond the core decompilation pipeline. These topics cover advanced Java language features, compiler-generated code patterns, and JAR file format extensions that require special processing.

For basic decompilation pipeline mechanics, see [Bytecode Analysis Pipeline](#4). For general class file structure handling, see [Class File System](#5). For output generation, see [Output Generation](#9).

---

## Overview

CFR handles several advanced scenarios that require special processing beyond straightforward bytecode-to-source translation:

| Topic | Purpose | Key Classes |
|-------|---------|-------------|
| Multi-Release JARs | Support for Java 9+ versioned class files | `ClassFileSourceImpl`, `DCCommonState`, `Driver` |
| Obfuscation Handling | Detection and optional deobfuscation of obfuscated code | `ObfuscationMapping`, `ClassRenamer`, `Op02Obf` |
| Synthetic Member Removal | Remove compiler-generated accessor methods and fields | `CodeAnalyserWholeClass`, `MethodPrototype` |
| Anonymous Class Processing | Special handling for anonymous inner classes | `ClassFile`, `CodeAnalyserWholeClass` |

Sources: [src/org/benf/cfr/reader/util/MiscConstants.java:1-35](), [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java:1-132](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/Op02Obf.java:1-25]()

---

## Multi-Release JAR Support

### Concept

Java 9 introduced multi-release JARs (JEP 238), which allow a single JAR to contain multiple versions of classes targeted at different Java platform versions. Classes are organized in a version-specific directory structure: `META-INF/versions/<version>/`.

**Multi-Release JAR Logic Flow**
```mermaid
graph TB
    subgraph "Multi-Release JAR Structure"
        Manifest["META-INF/MANIFEST.MF<br/>Multi-Release: true"]
        Base["Base Classes<br/>com/example/Foo.class"]
        V9["META-INF/versions/9/<br/>com/example/Foo.class"]
        V11["META-INF/versions/11/<br/>com/example/Foo.class"]
    end
    
    subgraph "CFR Processing"
        Detect["isMultiReleaseJar()<br/>Check manifest"]
        Parse["MULTI_RELEASE_PATH_PATTERN<br/>Extract version number"]
        Map["explicitlyLoadJar()<br/>Map by version"]
        Collisions["getVersionCollisions()<br/>Track duplicates"]
    end
    
    subgraph "Version Resolution"
        DCState["DCCommonState<br/>Version-aware lookup"]
        Loader["loadClassFileAtPath()<br/>Try versions in order"]
        Cache["classFileCache<br/>Per-version instances"]
    end
    
    Manifest --> Detect
    Base --> Parse
    V9 --> Parse
    V11 --> Parse
    
    Detect --> Map
    Parse --> Map
    Map --> Collisions
    
    Collisions --> DCState
    DCState --> Loader
    Loader --> Cache
```

Sources: [src/org/benf/cfr/reader/util/MiscConstants.java:28-33](), [src/org/benf/cfr/reader/state/DCCommonState.java:134-180]()

### Detection and Parsing

Multi-release JAR detection occurs when loading JAR content. CFR checks the manifest for the `Multi-Release: true` attribute and uses a regex pattern to identify versioned class paths.

**Manifest Detection:**
[src/org/benf/cfr/reader/state/DCCommonState.java:134-138]()

**Path Pattern Matching:**
[src/org/benf/cfr/reader/util/MiscConstants.java:33]()

The pattern `^META-INF/versions/(\d+)/(.*)$` captures the version number and the relative class path.

### Version Mapping

When processing a multi-release JAR, CFR builds a version-indexed map of classes using a `TreeMap<Integer, List<JavaTypeInstance>>` to maintain version ordering.

Sources: [src/org/benf/cfr/reader/state/DCCommonState.java:140-180](), [src/org/benf/cfr/reader/Driver.java:127-140]()

**Version Collision Detection:**
Classes appearing in multiple versions are tracked in `versionCollisions` via `dcCommonState.setCollisions()`.
[src/org/benf/cfr/reader/state/DCCommonState.java:94-100](), [src/org/benf/cfr/reader/Driver.java:128-129]()

For more details on version collision handling and class lookup, see [Multi-Release JAR Support](#10.1).

---

## Obfuscation Handling

### Obfuscation Mapping and Detection

CFR supports optional deobfuscation through the `ObfuscationMapping` interface and detects common control-flow obfuscation patterns in the `Op02` stage.

**Obfuscation Processing Pipeline**
```mermaid
graph TB
    subgraph "Mapping and Renaming"
        Mapping["ObfuscationMapping<br/>Name translations"]
        Renamer["ClassRenamer<br/>File system mapping"]
        Resolver["MemberNameResolver<br/>RENAME_DUP_MEMBERS"]
    end
    
    subgraph "Control Flow Deobfuscation"
        Detect["Op02Obf.detectObfuscations()"]
        Numeric["ControlFlowNumericObf<br/>XOR/Arithmetic cleanup"]
        Exceptions["ControlFlowIntDiv0Exception<br/>ControlFlowNullException"]
    end
    
    subgraph "Data Entities"
        DCState["DCCommonState<br/>Holds mapping state"]
        ClassFile["ClassFile<br/>Applies mapping during dump"]
    end
    
    Mapping --> DCState
    Renamer --> DCState
    Detect --> Numeric
    Detect --> Exceptions
    DCState --> ClassFile
    Resolver --> ClassFile
```

Sources: [src/org/benf/cfr/reader/state/DCCommonState.java:78-92](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/Op02Obf.java:1-25](), [src/org/benf/cfr/reader/Driver.java:79-81]()

### Control Flow Obfuscation

CFR identifies obfuscation patterns that use exceptions (like `ArithmeticException` from division by zero) or complex numeric identities to mask actual control flow.

**Key Implementation:**
- `Op02Obf.removeControlFlowExceptions`: Removes traps used for obfuscated jumps [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/Op02Obf.java:11-14]().
- `Op02Obf.removeNumericObf`: Cleans up opaque predicates [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/Op02Obf.java:16-18]().

For details on obfuscation detection and removal, see [Obfuscation Handling](#10.2).

---

## Synthetic Member Removal

Compilers generate synthetic members (fields and methods) that are not present in source code. CFR performs analysis to identify and hide these artifacts to produce cleaner output.

### Categories of Synthetic Members

| Category | Purpose | Removal Strategy |
|----------|---------|------------------|
| Outer `this` | Inner class access to outer instance | Hide field, remove constructor parameter |
| Accessors | Bridge private access across classes | Inline method at call sites |
| Friend Classes | Disambiguate overloaded constructors | Hide terminal parameter |

Sources: [src/org/benf/cfr/reader/util/MiscConstants.java:10-11](), [src/org/benf/cfr/reader/Driver.java:76-78]()

### Redundant Store Rewriting

During `Op02` processing, CFR identifies redundant local variable stores (e.g., a store followed immediately by an overwrite or a store of a value just loaded from the same register) and replaces them with `JVMInstr.NOP` or `JVMInstr.SWAP`.

[src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/Op02RedundantStoreRewriter.java:54-145]()

For details on synthetic constructor handling and accessor inlining, see [Synthetic Member Removal](#10.3).

---

## Anonymous Class Processing

Anonymous classes receive specialized processing throughout the analysis pipeline to restore their original syntax.

### Lifecycle Overview

CFR detects anonymous classes by name patterns (e.g., `Outer$1`) and uses attributes like `EnclosingMethod` to determine their scope.

**Anonymous Class Transformation**
```mermaid
graph LR
    subgraph "Code Entity Space"
        Class["ClassFile<br/>isInnerClass()"]
        Ctor["Method<br/>INIT_METHOD"]
        Usage["ConstructorInvokationSimple"]
    end
    
    subgraph "Natural Language Space"
        Detect["Identify Anonymous<br/>Inner Class"]
        Rewrite["Rewrite Constructor<br/>to hide captures"]
        Inference["Infer Base Type<br/>(Interface vs Class)"]
    end
    
    Class --> Detect
    Ctor --> Rewrite
    Usage --> Inference
```

Sources: [src/org/benf/cfr/reader/Driver.java:62-63](), [src/org/benf/cfr/reader/util/MiscConstants.java:8-11](), [src/org/benf/cfr/reader/util/MiscConstants.java:20-21]()

### Constructor and Capture Handling

Anonymous classes often capture variables from the enclosing scope, which the compiler turns into synthetic constructor arguments and fields. CFR's `CodeAnalyserWholeClass` (referenced in Driver) handles the hiding of these parameters.

For details on anonymous class lifecycle and base type inference, see [Anonymous Class Processing](#10.4).

---

## Path and Name Relocation

### File System Mapping

The `ClassFileRelocator` handles scenarios where class files exist at paths that don't match their declared package names. This is critical when decompiling individual files outside of a JAR or standard directory structure.

**Relocation Logic:**
- `getPossiblyRenamedPath`: Maps internal class names to physical file paths [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java:80-85]().
- `correctPath`: Adjusts paths based on relocation configuration [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java:106]().

Sources: [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java:37-38](), [src/org/benf/cfr/reader/state/ClassFileRelocator.java:1-136]()

---

# Page: Multi-Release JAR Support

# Multi-Release JAR Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/Driver.java](src/org/benf/cfr/reader/Driver.java)
- [src/org/benf/cfr/reader/Main.java](src/org/benf/cfr/reader/Main.java)
- [src/org/benf/cfr/reader/PluginRunner.java](src/org/benf/cfr/reader/PluginRunner.java)
- [src/org/benf/cfr/reader/state/ClassFileRelocator.java](src/org/benf/cfr/reader/state/ClassFileRelocator.java)
- [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java](src/org/benf/cfr/reader/state/ClassFileSourceImpl.java)
- [src/org/benf/cfr/reader/state/DCCommonState.java](src/org/benf/cfr/reader/state/DCCommonState.java)
- [src/org/benf/cfr/reader/util/MiscConstants.java](src/org/benf/cfr/reader/util/MiscConstants.java)
- [src/org/benf/cfr/reader/util/getopt/GetOptSinkFactory.java](src/org/benf/cfr/reader/util/getopt/GetOptSinkFactory.java)
- [src/org/benf/cfr/reader/util/getopt/MutableOptions.java](src/org/benf/cfr/reader/util/getopt/MutableOptions.java)
- [src/org/benf/cfr/reader/util/getopt/Options.java](src/org/benf/cfr/reader/util/getopt/Options.java)
- [src/org/benf/cfr/reader/util/output/DumperFactory.java](src/org/benf/cfr/reader/util/output/DumperFactory.java)

</details>



## Purpose and Scope

This document describes CFR's support for **multi-release JAR files** (introduced in Java 9), which allow a single JAR to contain different implementations of the same class for different Java versions. CFR detects multi-release JARs, tracks versioned class files, handles version collisions, and generates appropriately structured output for each version variant.

For information about general JAR processing and class loading, see the [Class File System documentation (Section 5)](). For output generation details, see [Output Generation (Section 9)]().

---

## Multi-Release JAR Specification

Multi-release JARs are identified by a manifest attribute and follow a specific directory structure defined in `MiscConstants`:

```mermaid
graph TD
    JAR["JAR File"]
    MANIFEST["META-INF/MANIFEST.MF<br/>Multi-Release: true"]
    BASE["Base Classes<br/>com/example/Foo.class"]
    V9["META-INF/versions/9/<br/>com/example/Foo.class"]
    V11["META-INF/versions/11/<br/>com/example/Foo.class"]
    
    JAR --> MANIFEST
    JAR --> BASE
    JAR --> V9
    JAR --> V11
    
    BASE -.version 0.-> BASE
    V9 -.version 9.-> V9
    V11 -.version 11.-> V11
```

**Sources:** [src/org/benf/cfr/reader/util/MiscConstants.java:28-33]()

---

## Detection and Loading

### Manifest Detection

CFR identifies multi-release JARs by checking the `Multi-Release` manifest attribute within the `JarContent` metadata:

| Constant | Value | Purpose |
|----------|-------|---------|
| `MANIFEST_PATH` | `"META-INF/MANIFEST.MF"` | Location of manifest file [src/org/benf/cfr/reader/util/MiscConstants.java:28]() |
| `MULTI_RELEASE_KEY` | `"Multi-Release"` | Manifest attribute name [src/org/benf/cfr/reader/util/MiscConstants.java:29]() |
| `MULTI_RELEASE_PREFIX` | `"META-INF/versions/"` | Directory prefix for versioned classes [src/org/benf/cfr/reader/util/MiscConstants.java:31]() |
| `MULTI_RELEASE_PATH_PATTERN` | `^META-INF/versions/(\d+)/(.*)$` | Regex to extract version and path [src/org/benf/cfr/reader/util/MiscConstants.java:33]() |

The detection logic is implemented in `DCCommonState.isMultiReleaseJar()`:

```mermaid
graph LR
    JC["JarContent"]
    GM["getManifestEntries()"]
    CHECK{"Multi-Release<br/>attribute?"}
    PARSE["Boolean.parseBoolean()"]
    TRUE["Return true"]
    FALSE["Return false"]
    
    JC --> GM
    GM --> CHECK
    CHECK -->|exists| PARSE
    CHECK -->|missing| FALSE
    PARSE --> TRUE
```

**Sources:** [src/org/benf/cfr/reader/state/DCCommonState.java:134-138](), [src/org/benf/cfr/reader/util/MiscConstants.java:28-33]()

---

## Class Organization by Version

### Version Parsing and Classification

When loading a multi-release JAR via `explicitlyLoadJar`, CFR parses each class file path and organizes classes by version number into a `TreeMap<Integer, List<JavaTypeInstance>>`:

```mermaid
graph TB
    LOAD["explicitlyLoadJar()"]
    CHECK{"isMultiReleaseJar()?"}
    ITERATE["Iterate class files"]
    MATCH{"Path matches<br/>MULTI_RELEASE_PATH_PATTERN?"}
    EXTRACT["Extract version from group(1)<br/>Extract path from group(2)"]
    BASE["version = 0<br/>(base version)"]
    ADDMAP["Add to TreeMap&lt;Integer, List&lt;JavaTypeInstance&gt;&gt;"]
    
    LOAD --> CHECK
    CHECK -->|yes| ITERATE
    CHECK -->|no| ITERATE
    ITERATE --> MATCH
    MATCH -->|yes| EXTRACT
    MATCH -->|no| BASE
    EXTRACT --> ADDMAP
    BASE --> ADDMAP
```

The implementation in `DCCommonState.explicitlyLoadJar()` uses `MULTI_RELEASE_PATH_PATTERN` to parse versioned paths:

- Pattern captures version number: `matcher.group(1)` [src/org/benf/cfr/reader/state/DCCommonState.java:160-162]()
- Pattern captures class path: `matcher.group(2)` [src/org/benf/cfr/reader/state/DCCommonState.java:163]()
- Base classes (not in versioned directories) are assigned version `0` [src/org/benf/cfr/reader/state/DCCommonState.java:155]()

**Sources:** [src/org/benf/cfr/reader/state/DCCommonState.java:140-180](), [src/org/benf/cfr/reader/util/MiscConstants.java:33]()

---

## Version Collision Detection

### Collision Identification

CFR tracks classes that appear in multiple versions to handle naming conflicts and provide informative output. This is performed by `Driver.getVersionCollisions()`:

```mermaid
graph TB
    TYPES["TreeMap&lt;Integer, List&lt;JavaTypeInstance&gt;&gt;<br/>Organized by version"]
    GVC["getVersionCollisions()"]
    CHECK{"clstypes.size() &lt;= 1?"}
    EMPTY["Return empty set"]
    ITERATE["Iterate all versions"]
    SEEN["Set&lt;JavaTypeInstance&gt; seen"]
    COLL["Set&lt;JavaTypeInstance&gt; collisions"]
    ADD{"Already in seen?"}
    MARK["Add to collisions"]
    RETURN["Return collisions"]
    
    TYPES --> GVC
    GVC --> CHECK
    CHECK -->|yes| EMPTY
    CHECK -->|no| ITERATE
    ITERATE --> SEEN
    ITERATE --> COLL
    SEEN --> ADD
    ADD -->|yes| MARK
    MARK --> RETURN
```

The `versionCollisions` set is stored in `DCCommonState` and made available to other components:

| Method | Purpose |
|--------|---------|
| `getVersionCollisions()` | Returns set of types appearing in multiple versions [src/org/benf/cfr/reader/state/DCCommonState.java:98-100]() |
| `setCollisions()` | Sets the collision tracking set [src/org/benf/cfr/reader/state/DCCommonState.java:94-96]() |

**Sources:** [src/org/benf/cfr/reader/Driver.java:176-186](), [src/org/benf/cfr/reader/state/DCCommonState.java:94-100]()

---

## Version-Specific Class Loading

### Hierarchical Lookup Strategy

For versioned classes, CFR creates a specialized `DCCommonState` that implements a fallback lookup strategy in `Driver.doJarVersionTypes()`:

```mermaid
graph TD
    REQ["Request class X"]
    V11["Try META-INF/versions/11/X"]
    V10["Try META-INF/versions/10/X"]
    V9["Try META-INF/versions/9/X"]
    V0["Try X (base)"]
    FOUND["Return ClassFile"]
    FAIL["Throw CannotLoadClassException"]
    
    REQ --> V11
    V11 -->|found| FOUND
    V11 -->|not found| V10
    V10 -->|found| FOUND
    V10 -->|not found| V9
    V9 -->|found| FOUND
    V9 -->|not found| V0
    V0 -->|found| FOUND
    V0 -->|not found| FAIL
```

The implementation creates a custom `DCCommonState` using a `BinaryFunction` that:

1. Iterates through `versionsSeen` in reverse order (newest to oldest) [src/org/benf/cfr/reader/Driver.java:202-203]()
2. Attempts to load from `META-INF/versions/{version}/{path}` [src/org/benf/cfr/reader/Driver.java:204-205]()
3. Falls back to base version (version 0) if not found [src/org/benf/cfr/reader/Driver.java:210]()
4. Throws `CannotLoadClassException` if class not found in any version [src/org/benf/cfr/reader/Driver.java:214]()

**Sources:** [src/org/benf/cfr/reader/Driver.java:188-218]()

---

## Inner Class Handling

### Outer Class Resolution

When processing versioned inner classes, CFR ensures their outer classes are also included via `addMissingOuters()`:

```mermaid
graph TB
    VERS["Versioned classes<br/>(version &gt; 0)"]
    INNER{"Is inner class?"}
    OUTER["Get outer class"]
    INDIST{"In distinct set?"}
    ADD["Add to toAdd set"]
    RECURSE["Check outer's outer"]
    APPEND["Append toAdd to version list"]
    
    VERS --> INNER
    INNER -->|yes| OUTER
    INNER -->|no| APPEND
    OUTER --> INDIST
    INDIST -->|no| ADD
    INDIST -->|yes| RECURSE
    ADD --> RECURSE
    RECURSE --> INNER
```

The `addMissingOuters()` method in `Driver`:
- Iterates through each versioned class [src/org/benf/cfr/reader/Driver.java:159]()
- Uses `InnerClassInfo.getOuterClass()` to find outer classes [src/org/benf/cfr/reader/Driver.java:163]()
- Adds missing outers to ensure complete class hierarchies [src/org/benf/cfr/reader/Driver.java:165-168]()
- Prevents processing of orphaned inner classes.

**Sources:** [src/org/benf/cfr/reader/Driver.java:156-174]()

---

## Output Generation

### Version-Specific Output Paths

CFR generates separate output for each version, prefixing paths with the version directory structure using `DumperFactory.getFactoryWithPrefix()`:

```mermaid
graph LR
    BASE["Base class output<br/>com/example/Foo.java"]
    V9["Version 9 output<br/>/META-INF/versions/9/<br/>com/example/Foo.java"]
    V11["Version 11 output<br/>/META-INF/versions/11/<br/>com/example/Foo.java"]
    
    BASE -.version 0.-> BASE
    V9 -.version 9.-> V9
    V11 -.version 11.-> V11
```

| Parameter | Type | Purpose |
|-----------|------|---------|
| `prefix` | `String` | Output path prefix (e.g., `/META-INF/versions/9/`) [src/org/benf/cfr/reader/util/output/DumperFactory.java:19]() |
| `version` | `int` | Version number for tracking [src/org/benf/cfr/reader/util/output/DumperFactory.java:19]() |

**Sources:** [src/org/benf/cfr/reader/Driver.java:197](), [src/org/benf/cfr/reader/util/output/DumperFactory.java:19]()

---

## Complete Processing Flow

### End-to-End Multi-Release JAR Processing

```mermaid
graph TB
    START["Driver.doJar()"]
    LOAD["dcCommonState.explicitlyLoadJar()"]
    
    subgraph "JarContent Processing"
        MANIFEST["Check manifest<br/>isMultiReleaseJar()"]
        PARSE["Parse paths with<br/>MULTI_RELEASE_PATH_PATTERN"]
        ORGANIZE["Organize into<br/>TreeMap&lt;Integer, List&lt;Type&gt;&gt;"]
    end
    
    COLLISIONS["getVersionCollisions()"]
    SETCOLL["dcCommonState.setCollisions()"]
    OUTER["addMissingOuters()"]
    
    subgraph "Version Processing"
        ITERATE["Iterate versions"]
        CREATEDC["Create version-specific<br/>DCCommonState"]
        CREATEDF["Create prefixed<br/>DumperFactory"]
        PROCESS["doJarVersionTypes()"]
    end
    
    START --> LOAD
    LOAD --> MANIFEST
    MANIFEST --> PARSE
    PARSE --> ORGANIZE
    ORGANIZE --> COLLISIONS
    COLLISIONS --> SETCOLL
    SETCOLL --> OUTER
    OUTER --> ITERATE
    ITERATE --> CREATEDC
    CREATEDC --> CREATEDF
    CREATEDF --> PROCESS
```

**Sources:** [src/org/benf/cfr/reader/Driver.java:114-149]()

---

## Key Classes and Methods

### Primary Components

| Component | Location | Responsibility |
|-----------|----------|----------------|
| `MiscConstants` | [src/org/benf/cfr/reader/util/MiscConstants.java]() | Defines constants for manifest keys, path patterns [src/org/benf/cfr/reader/util/MiscConstants.java:28-33]() |
| `DCCommonState.explicitlyLoadJar()` | [src/org/benf/cfr/reader/state/DCCommonState.java:140-180]() | Loads JAR, parses versions, organizes classes |
| `DCCommonState.isMultiReleaseJar()` | [src/org/benf/cfr/reader/state/DCCommonState.java:134-138]() | Checks manifest for multi-release attribute |
| `Driver.doJar()` | [src/org/benf/cfr/reader/Driver.java:114-149]() | Orchestrates multi-release JAR processing |
| `Driver.getVersionCollisions()` | [src/org/benf/cfr/reader/Driver.java:176-186]() | Identifies classes in multiple versions |
| `Driver.addMissingOuters()` | [src/org/benf/cfr/reader/Driver.java:156-174]() | Ensures outer classes are included |
| `Driver.doJarVersionTypes()` | [src/org/benf/cfr/reader/Driver.java:188-280]() | Processes classes for specific version |

---

## Configuration and Options

### Relevant Configuration Options

Multi-release JAR processing is automatic when detected, but several options from `OptionsImpl` affect behavior:

| Option | Effect |
|--------|--------|
| `DECOMPILE_INNER_CLASSES` | Controls whether inner classes in versioned directories are processed [src/org/benf/cfr/reader/Driver.java:76-78]() |
| `METHODNAME` | Can filter decompilation to a specific method across versions [src/org/benf/cfr/reader/Driver.java:94-105]() |
| `OUTPUT_DIR` | Determines where versioned output is written [src/org/benf/cfr/reader/PluginRunner.java:90-92]() |

**Sources:** [src/org/benf/cfr/reader/Driver.java:76-105](), [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java]()

---

## Edge Cases and Error Handling

### Malformed Version Paths

CFR handles malformed version paths gracefully during `explicitlyLoadJar`:

```mermaid
graph LR
    PARSE["Regex match attempt"]
    EXTRACT{"Extract version<br/>Integer.parseInt()?"}
    SUCCESS["Process as versioned"]
    IGNORE["Ignore file<br/>(JRE won't see it)"]
    
    PARSE --> EXTRACT
    EXTRACT -->|success| SUCCESS
    EXTRACT -->|exception| IGNORE
```

If a path matches the pattern but the version number is invalid (non-integer), CFR catches the exception and treats it as a non-versioned file or ignores it [src/org/benf/cfr/reader/state/DCCommonState.java:161-171]().

### Missing Classes in Version Chain

The hierarchical lookup in `Driver.doJarVersionTypes()` ensures that if a class exists only in the base version, all versioned outputs can still reference it correctly through the fallback mechanism.

**Sources:** [src/org/benf/cfr/reader/state/DCCommonState.java:161-171](), [src/org/benf/cfr/reader/Driver.java:200-217]()

---

# Page: Obfuscation Handling

# Obfuscation Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/Driver.java](src/org/benf/cfr/reader/Driver.java)
- [src/org/benf/cfr/reader/Main.java](src/org/benf/cfr/reader/Main.java)
- [src/org/benf/cfr/reader/PluginRunner.java](src/org/benf/cfr/reader/PluginRunner.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/ControlFlowIntDiv0Exception.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/ControlFlowIntDiv0Exception.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/ControlFlowNullException.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/ControlFlowNullException.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/ControlFlowNumericObf.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/ControlFlowNumericObf.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/Op02Obf.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/Op02Obf.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/SimpleControlFlowBase.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/SimpleControlFlowBase.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op03obf/Op03Obf.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op03obf/Op03Obf.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/Op02RedundantStoreRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/Op02RedundantStoreRewriter.java)
- [src/org/benf/cfr/reader/state/ClassFileRelocator.java](src/org/benf/cfr/reader/state/ClassFileRelocator.java)
- [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java](src/org/benf/cfr/reader/state/ClassFileSourceImpl.java)
- [src/org/benf/cfr/reader/state/DCCommonState.java](src/org/benf/cfr/reader/state/DCCommonState.java)
- [src/org/benf/cfr/reader/util/MiscConstants.java](src/org/benf/cfr/reader/util/MiscConstants.java)
- [src/org/benf/cfr/reader/util/getopt/GetOptSinkFactory.java](src/org/benf/cfr/reader/util/getopt/GetOptSinkFactory.java)
- [src/org/benf/cfr/reader/util/getopt/MutableOptions.java](src/org/benf/cfr/reader/util/getopt/MutableOptions.java)
- [src/org/benf/cfr/reader/util/getopt/Options.java](src/org/benf/cfr/reader/util/getopt/Options.java)
- [src/org/benf/cfr/reader/util/output/DumperFactory.java](src/org/benf/cfr/reader/util/output/DumperFactory.java)

</details>



## Purpose and Scope

This page documents CFR's detection and removal mechanisms for bytecode obfuscation techniques. CFR handles multiple categories of obfuscation including control flow manipulation, exception-based patterns, and numeric obfuscation. These mechanisms operate primarily during the Op02 stage of the analysis pipeline, though some obfuscation recovery strategies are triggered during error recovery passes.

For information about the overall analysis pipeline, see [Architecture Overview](3) and [Bytecode Analysis Pipeline](4).

---

## Obfuscation Detection Architecture

CFR's obfuscation handling is integrated into the bytecode transformation pipeline, primarily activating during the Op02 stage when stack analysis and exception handling occur. The system uses configuration flags to enable specific obfuscation removal strategies.

### Pipeline Integration

```mermaid
graph TB
    subgraph "Op01: Raw Instructions"
        Op01["Op01WithProcessedDataAndByteJumps<br/>Raw bytecode graph"]
    end
    
    subgraph "Op02: Obfuscation Removal Stage"
        Op02["Op02WithProcessedDataAndRefs<br/>Stack analysis"]
        
        ExcAgg["ExceptionAggregator<br/>Exception block analysis"]
        
        subgraph "Obfuscation Handlers"
            CtrlFlow["Op02Obf.removeControlFlowExceptions<br/>Control flow deobfuscation"]
            NumObf["Op02Obf.removeNumericObf<br/>Numeric pattern removal"]
            ExcPrune["aggressiveImpossiblePruning<br/>Impossible exception removal"]
            RethrowPrune["aggressiveRethrowPruning<br/>Pointless rethrow removal"]
        end
        
        Options["Options flags:<br/>CONTROL_FLOW_OBF<br/>ANTI_OBF<br/>FORCE_PRUNE_EXCEPTIONS"]
    end
    
    subgraph "Op03: Post-obfuscation"
        Op03["Op03SimpleStatement<br/>SSA form analysis"]
    end
    
    Op01 --> Op02
    Op02 --> ExcAgg
    
    Options -.enables.-> CtrlFlow
    Options -.enables.-> NumObf
    Options -.enables.-> ExcPrune
    Options -.enables.-> RethrowPrune
    
    ExcAgg --> RethrowPrune
    ExcAgg --> ExcPrune
    
    CtrlFlow --> Op02
    NumObf --> Op02
    ExcPrune --> ExcAgg
    RethrowPrune --> ExcAgg
    
    Op02 --> Op03
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/Op02Obf.java:10-25](), [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:360-415]()

---

## Control Flow Obfuscation

Control flow obfuscation typically involves inserting bogus exception handlers or manipulating jump patterns to confuse decompilers. CFR detects and removes these patterns during Op02 processing using the `Op02Obf` utility class [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/Op02Obf.java:10-25]().

### Control Flow Deobfuscation Process

The `Op02Obf.removeControlFlowExceptions` method [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/Op02Obf.java:11-14]() removes exception handlers that are used purely for control flow obfuscation rather than legitimate exception handling. It specifically targets patterns like `ControlFlowIntDiv0Exception` and `ControlFlowNullException` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/Op02Obf.java:12-13]().

```mermaid
graph LR
    subgraph "Control Flow Obfuscation Removal [Op02Obf]"
        Check["Check CONTROL_FLOW_OBF option"]
        
        RemoveExc["removeControlFlowExceptions<br/>Identify fake exception handlers"]
        
        Div0["ControlFlowIntDiv0Exception.process"]
        NullEx["ControlFlowNullException.process"]
        
        RemoveNum["removeNumericObf<br/>Remove numeric obfuscation patterns"]
        
        Result["Cleaned Op02 list"]
    end
    
    Check -->|enabled| RemoveExc
    RemoveExc --> Div0
    Div0 --> NullEx
    NullEx --> RemoveNum
    RemoveNum --> Result
```

**Implementation Details:**
- `ControlFlowIntDiv0Exception`: Detects `try-catch` blocks where the `try` block contains a division by zero used as a jump mechanism [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/Op02Obf.java:12]().
- `ControlFlowNullException`: Detects patterns where `null` dereferences are caught to mask control flow [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/Op02Obf.java:13]().
- `ControlFlowNumericObf`: Cleans up arithmetic patterns that evaluate to constants but are used to hide branch targets [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/Op02Obf.java:17]().

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/Op02Obf.java:10-25](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op02obf/SimpleControlFlowBase.java:13-28]()

---

## Exception-Based Obfuscation

Exception-based obfuscation involves using try-catch blocks for control flow rather than exception handling. CFR provides multiple levels of exception pruning to handle different obfuscation patterns.

### Exception Pruning Strategies

| Strategy | Enabled By | Aggressiveness | Purpose |
|----------|-----------|----------------|---------|
| **Basic Rethrow Pruning** | `FORCE_PRUNE_EXCEPTIONS` | Low | Removes `try { x } catch (e) { throw e }` when not nested |
| **Impossible Exception Pruning** | `ANTI_OBF` flag | Medium | Removes exception handlers for impossible exceptions |
| **Synchronized Handler Removal** | `FORCE_PRUNE_EXCEPTIONS` | Medium | Removes exception handlers around synchronized blocks |

```mermaid
graph TB
    subgraph "Exception Pruning Decision Tree"
        Check["FORCE_PRUNE_EXCEPTIONS<br/>option enabled?"]
        
        Rethrow["aggressiveRethrowPruning<br/>Remove pointless rethrows"]
        
        AntiObf["ANTI_OBF<br/>option enabled?"]
        
        Impossible["aggressiveImpossiblePruning<br/>Remove impossible handlers"]
        
        Sync["removeSynchronisedHandlers<br/>Remove synchronized exception wrappers"]
        
        Done["Continue pipeline"]
    end
    
    Check -->|yes| Rethrow
    Check -->|no| Done
    Rethrow --> AntiObf
    AntiObf -->|yes| Impossible
    AntiObf -->|no| Sync
    Impossible --> Sync
    Sync --> Done
```

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:377-394]()

---

## Configuration Options

CFR exposes several options to control obfuscation handling behavior. These are defined in `OptionsImpl` and accessed via the `Options` interface [src/org/benf/cfr/reader/util/getopt/Options.java:3-10]().

### Primary Obfuscation Options

| Option | Type | Default | Effect |
|--------|------|---------|--------|
| `CONTROL_FLOW_OBF` | Boolean | False | Enables control flow deobfuscation in Op02 [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:410]() |
| `ANTI_OBF` | Boolean | False | Enables impossible exception pruning [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:387]() |
| `FORCE_PRUNE_EXCEPTIONS` | Troolean | FALSE | Enables aggressive exception pruning [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:377]() |
| `RENAME_DUP_MEMBERS` | Boolean | False | Triggers `MemberNameResolver` to fix name collisions [src/org/benf/cfr/reader/Driver.java:79-81]() |

### Recovery-Triggered Options

During recovery passes (when normal decompilation fails), CFR may automatically enable certain obfuscation handling features. This is managed by `DCCommonState` and `CodeAnalyser` [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:115-161]().

**Sources:** [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:115-161](), [src/org/benf/cfr/reader/Driver.java:79-81]()

---

## Attribute Obfuscation

Some obfuscators manipulate class file attributes or omit expected metadata. CFR handles these cases through the `ObfuscationMapping` system [src/org/benf/cfr/reader/mapping/ObfuscationMapping.java]().

### Inner Class Attribute Handling

When decompiling inner classes, CFR checks whether the obfuscation mapping provides more trustworthy information than the class file attributes. Misleading inner class information can be corrected if an external mapping is provided [src/org/benf/cfr/reader/entities/ClassFile.java:404-411]().

### Redundant Store Rewriting

In Op02, CFR performs redundant store removal via `Op02RedundantStoreRewriter` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/Op02RedundantStoreRewriter.java:16-53](). This handles obfuscation where extra `istore`/`iload` sequences are inserted to confuse data flow.

```mermaid
graph TD
    subgraph "Op02RedundantStoreRewriter.removeOverwrittenStores"
        Scan["Iterate through Op02 list"]
        CheckStore["Is instruction a store?"]
        CheckPrev["Was there a store since last cutoff?"]
        CheckLoads["Have there been loads since store?"]
        NopOut["Nop out redundant store/load pairs"]
    end
    
    Scan --> CheckStore
    CheckStore -->|Yes| CheckPrev
    CheckPrev -->|Yes| CheckLoads
    CheckLoads -->|0 loads| NopOut
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op2rewriters/Op02RedundantStoreRewriter.java:54-137](), [src/org/benf/cfr/reader/entities/ClassFile.java:396-412]()

---

## Integration with Recovery System

Obfuscation handling is tightly integrated with CFR's recovery system. When standard decompilation fails, CFR attempts multiple recovery passes with progressively aggressive obfuscation removal strategies [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:98-161]().

### Comments and Warnings

When obfuscation handling strategies are applied, CFR adds comments to document the transformations via `DecompilerComment` [src/org/benf/cfr/reader/util/DecompilerComment.java:14-22](). For instance, if a type is renamed due to obfuscation, `DCCommonState.renamedTypeComment` generates a "Renamed from..." comment [src/org/benf/cfr/reader/state/DCCommonState.java:126-132]().

**Sources:** [src/org/benf/cfr/reader/state/DCCommonState.java:126-132](), [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:98-161]()

---

# Page: Synthetic Member Removal

# Synthetic Member Removal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/BadCompareRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/BadCompareRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ClassifyGotos.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ClassifyGotos.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ExceptionRewriters.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ExceptionRewriters.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/PointlessExpressions.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/PointlessExpressions.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/InnerClassConstructorRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/InnerClassConstructorRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/PointlessStructuredExpressions.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/PointlessStructuredExpressions.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/RedundantSuperRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/RedundantSuperRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticOuterRefRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticOuterRefRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/checker/IllegalReturnChecker.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/checker/IllegalReturnChecker.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/checker/VoidVariableChecker.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/checker/VoidVariableChecker.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/LValue.java](src/org/benf/cfr/reader/bytecode/analysis/parse/LValue.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/AbstractLValue.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/AbstractLValue.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/ArrayVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/ArrayVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StackSSALabel.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StackSSALabel.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java](src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredExpressionStatement.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredExpressionStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/variables/Ident.java](src/org/benf/cfr/reader/bytecode/analysis/variables/Ident.java)
- [src/org/benf/cfr/reader/bytecode/analysis/variables/VariableFactory.java](src/org/benf/cfr/reader/bytecode/analysis/variables/VariableFactory.java)

</details>



## Purpose and Scope

Synthetic Member Removal is the process of identifying, hiding, and rewriting compiler-generated synthetic members (fields, methods, and constructor parameters) that exist in bytecode but should not appear in decompiled source code. This system focuses specifically on synthetic members related to inner classes, including:

- Implicit outer class references (`this$0` fields and constructor parameters)
- Synthetic accessor methods for private member access (accessor inlining)
- Synthetic constructor parameters used as "friend tokens"
- Nested synthetic outer reference chains

This functionality is controlled by the `REMOVE_INNER_CLASS_SYNTHETICS` option and is part of whole-class analysis. For information about other synthetic constructs like enums, see [Enum Desugaring](#9.3). For general inner class handling, see [Inner Classes](#5.4).

## Overview

When compiling inner classes, the Java compiler automatically generates synthetic members to enable inner-to-outer communication and private member access. These synthetic constructs are implementation details that should be hidden from decompiled output to produce clean, readable source code.

### Synthetic Member Categories

The removal system handles three primary categories:

| Category | Description | Examples |
|----------|-------------|----------|
| **Outer References** | Fields storing reference to enclosing instance | `this$0`, `this$1`, `val$captured` |
| **Accessor Methods** | Bridge methods for private member access | `access$000`, `access$100` |
| **Constructor Tokens** | Hidden parameters preventing unauthorized instantiation | Synthetic `Class` parameter at end |

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java:58-62](), [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java:67-70]()

## Processing Pipeline

Synthetic member removal occurs across multiple analysis passes to ensure proper ordering of transformations. The `SyntheticAccessorRewriter` specifically handles the inlining of bridge methods during the Op04 stage.

```mermaid
graph TB
    subgraph "Op04 Transformation Pipeline"
        Op04Root["Op04StructuredStatement (Root)"]
        Lin["MiscStatementTools.linearise()"]
        SAR["SyntheticAccessorRewriter.rewrite()"]
        
        Op04Root --> Lin
        Lin --> SAR
    end
    
    subgraph "SyntheticAccessorRewriter Logic"
        RE["rewriteExpression()"]
        RFE["rewriteFunctionExpression()"]
        Match["WildcardMatch Patterns"]
        
        SAR --> RE
        RE --> RFE
        RFE --> Match
    end
```

**Figure 1: Synthetic Accessor Rewriting Data Flow**

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java:70-77](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java:83-94]()

## Outer This Removal

### Detection and Field Handling

The decompiler identifies implicit outer class references by looking for synthetic fields (typically named `this$0`). In `FieldVariable`, the method `isOuterRef()` checks if the underlying `ClassFileField` is marked as a synthetic outer reference [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java:67-70]().

When dumping code, `FieldVariable` suppresses the explicit `this.` prefix for these synthetic references if they refer to the immediate outer class [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java:128-135]().

### Nested Outer Reference Simplification

Eclipse and other compilers sometimes chain outer accessors (e.g., `this.this$0.this$0`). CFR handles this in `rewriteLeftNestedSyntheticOuterRefs()`, which collapses these chains into a single reference to the target outer instance [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java:156-170]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        FV["FieldVariable"]
        CFF["ClassFileField"]
        LVE["LValueExpression"]
    end

    subgraph "Transformation Logic"
        isOR["isOuterRef()"]
        rNSOR["rewriteLeftNestedSyntheticOuterRefs()"]
    end

    FV -->|contains| CFF
    CFF -->|queried by| isOR
    isOR -->|triggers| rNSOR
    rNSOR -->|unwraps| LVE
```

**Figure 2: Outer Reference Transformation Mapping**

Sources: [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java:67-88](), [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java:156-170]()

## Accessor Method Inlining

The `SyntheticAccessorRewriter` is responsible for replacing calls to `access$nnn` methods with direct field or method access. It uses a `WildcardMatch` system to identify the structure of the synthetic method and determine how to inline it.

### Pattern Matching with WildcardMatch

The rewriter defines several string constants to track match results in the `WildcardMatch` state:
- `RETURN_LVALUE`: The field or variable being returned [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java:109]().
- `MUTATION1/2/3`: Variables involved in `++` or `--` operations [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java:110-112]().
- `SUPER_INVOKE`: Identifies calls to `super.method()` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java:118]().

### Rewriting Logic

The rewriter traverses the Op04 tree and applies transformations to `StaticFunctionInvokation` expressions [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java:87-92](). If a static method call matches a known accessor pattern (like a getter or setter for a private field in an outer class), it is replaced by the direct expression.

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java:102-120](), [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:42-57]()

## Synthetic Constructor Handling

Inner class constructors often have synthetic parameters added by the compiler. These are managed during the variable factory phase and the Op04 transformation.

### Variable Factory Integration

`VariableFactory` handles the initial mapping of stack slots to variables. It distinguishes between regular arguments and synthetic ones, using `MethodPrototype` to determine which arguments should be hidden or treated as implicit `this` references [src/org/benf/cfr/reader/bytecode/analysis/variables/VariableFactory.java:26-46]().

### Temporary Variable Cleanup

During synthetic removal, many temporary variables (e.g., `cfr_temp_nnn`) are created. The `PointlessExpressions` rewriter removes assignments that become redundant after synthetic removal, such as `x = x` [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/PointlessExpressions.java:31-44]().

```mermaid
graph TD
    subgraph "LValue Hierarchy"
        LV["LocalVariable"]
        SV["StaticVariable"]
        FV["FieldVariable"]
        SSAL["StackSSALabel"]
    end

    subgraph "Removal Helpers"
        VF["VariableFactory"]
        PE["PointlessExpressions"]
        BCR["BadCompareRewriter"]
    end

    VF -->|creates| LV
    VF -->|marks| LV
    PE -->|removes| LV
    BCR -->|rewrites| SSAL
```

**Figure 3: Variable Management during Synthetic Removal**

Sources: [src/org/benf/cfr/reader/bytecode/analysis/variables/VariableFactory.java:59-62](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/PointlessExpressions.java:31-44](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/BadCompareRewriter.java:58-63]()

## Summary of Key Classes

| Class | Role in Synthetic Removal |
|-------|---------------------------|
| `SyntheticAccessorRewriter` | Inlines bridge methods (`access$nnn`) using pattern matching [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java:58](). |
| `WildcardMatch` | Provides the infrastructure for matching expression patterns in synthetic methods [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:37](). |
| `FieldVariable` | Handles detection and simplification of `this$0` chains [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java:156](). |
| `VariableFactory` | Manages the creation of `LocalVariable` objects and identifies ignored/synthetic slots [src/org/benf/cfr/reader/bytecode/analysis/variables/VariableFactory.java:17](). |
| `PointlessExpressions` | Cleans up NOP-equivalent statements resulting from removal [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/PointlessExpressions.java:19](). |

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java:58](), [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:37](), [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java:156](), [src/org/benf/cfr/reader/bytecode/analysis/variables/VariableFactory.java:17](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/PointlessExpressions.java:19]()

---

# Page: Anonymous Class Processing

# Anonymous Class Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AnonymousClassConstructorRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AnonymousClassConstructorRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java](src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/BoundSuperCollector.java](src/org/benf/cfr/reader/bytecode/analysis/types/BoundSuperCollector.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/InnerClassInfo.java](src/org/benf/cfr/reader/bytecode/analysis/types/InnerClassInfo.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java](src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java)
- [src/org/benf/cfr/reader/entities/attributes/AttributeInnerClasses.java](src/org/benf/cfr/reader/entities/attributes/AttributeInnerClasses.java)
- [src/org/benf/cfr/reader/entities/attributes/AttributeSourceFile.java](src/org/benf/cfr/reader/entities/attributes/AttributeSourceFile.java)

</details>



## Purpose and Scope

This document covers CFR's processing of anonymous inner classes, including their detection, base type inference, constructor wrapping, and output generation. Anonymous classes require special handling because they have no explicit type name in the declaring method and must be inferred from their superclass or implemented interface.

For general inner class handling, see [Inner Classes](#5.4). For output generation of anonymous classes, see [Class-Specific Dumpers](#9.2). For synthetic member removal related to inner classes, see [Synthetic Member Removal](#10.3).

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:1-156](), [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java:1-145]()

## Lifecycle Overview

Anonymous class processing occurs in multiple stages across the decompilation pipeline:

```mermaid
graph TB
    subgraph "Op03: Creation Detection"
        NewObj["new AnonymousType()"]
        InvokeSpecial["invokespecial &lt;init&gt;"]
    end
    
    subgraph "Creation Collection Phase"
        Collector["CreationCollector"]
        InnerCheck["Check isAnonymousClass()"]
        WrapCtor["Wrap in ConstructorInvokationAnonymousInner"]
    end
    
    subgraph "Base Type Inference"
        LoadClass["Load ClassFile for anonymous type"]
        InferBase["ClassFile.getAnonymousTypeBase()"]
        BindingSuper["BindingSuperContainer.getMostLikelyAnonymousType()"]
        ForceDelegate["InferredJavaType.forceDelegate()"]
    end
    
    subgraph "Var Eligibility Java 10+"
        CheckVersion["classFile.getClassFileVersion()"]
        MarkVar["inferredJavaType.shallowSetCanBeVar()"]
        ConfirmVar["inferredJavaType.confirmVarIfPossible()"]
    end
    
    subgraph "Op04: Constructor Rewriting"
        CtorRewriter["AnonymousClassConstructorRewriter"]
        RemoveSuper["Remove initial super() call"]
    end
    
    subgraph "Output Generation"
        DumperSelect["Select ClassFileDumperAnonymousInner"]
        DumpInline["Dump inline at usage site"]
    end
    
    NewObj --> InvokeSpecial
    InvokeSpecial --> Collector
    Collector --> InnerCheck
    InnerCheck --> WrapCtor
    
    WrapCtor --> LoadClass
    LoadClass --> InferBase
    InferBase --> BindingSuper
    BindingSuper --> ForceDelegate
    
    ForceDelegate --> CheckVersion
    CheckVersion --> MarkVar
    MarkVar --> ConfirmVar
    
    ConfirmVar --> CtorRewriter
    CtorRewriter --> RemoveSuper
    
    RemoveSuper --> DumperSelect
    DumperSelect --> DumpInline
```

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:109-255](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AnonymousClassConstructorRewriter.java:20-52]()

## Anonymous Class Detection and Wrapping

The `CreationCollector` identifies anonymous class constructions during the `condenseConstructions` method by checking the `InnerClassInfo` of the constructed type.

### Detection Logic

| Check | Method | Purpose |
|-------|--------|---------|
| Anonymous flag | `innerClassInfo.isAnonymousClass()` | Identifies anonymous vs named inner classes |
| Class file availability | `dcCommonState.getClassFile(lValueType)` | Loads metadata for type inference |
| Method-scoped | `innerClassInfo.isMethodScopedClass()` | Distinguishes local vs member classes |

**Detection Flow**:

```mermaid
graph TB
    Start["MemberFunctionInvokation to &lt;init&gt;"]
    GetType["lValueType = invokation.getClassTypeInstance()"]
    GetInner["innerClassInfo = lValueType.getInnerClassHereInfo()"]
    IsAnon{"isAnonymousClass()?"}
    
    CreateAnon["Create ConstructorInvokationAnonymousInner"]
    CreateSimple["Create ConstructorInvokationSimple"]
    
    NoteUsage["anonymousClassUsage.note(classFile, ctor)"]
    
    Start --> GetType
    GetType --> GetInner
    GetInner --> IsAnon
    
    IsAnon -->|Yes| CreateAnon
    IsAnon -->|No| CreateSimple
    
    CreateAnon --> NoteUsage
```

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:139-186](), [src/org/benf/cfr/reader/bytecode/analysis/types/InnerClassInfo.java:28-30]()

### Construction Wrapping

When an anonymous class is detected, CFR creates a `ConstructorInvokationAnonymousInner` expression:

[src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:146-156]()

Key aspects:
- **Embedded location**: Uses `BytecodeLoc.NONE` since location is in the invokation itself.
- **Arguments**: Passes through constructor arguments from `MemberFunctionInvokation`.
- **Type inference**: Shares `inferredJavaType` with the LValue being assigned.
- **State**: Requires `DCCommonState` for class file loading.

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java:25-45]()

## Base Type Inference

Anonymous classes cannot be referred to by name in their declaring method. CFR must infer what type to use for the variable's declaration.

### Inference Strategy

```mermaid
graph TB
    Start["Anonymous type detected"]
    LoadClass{"ClassFile available?"}
    
    subgraph "Direct Inference classFile != null"
        GetBase["ClassFile.getAnonymousTypeBase()"]
        ForceDelegate1["inferredJavaType.forceDelegate(baseType)"]
    end
    
    subgraph "Fallback Inference classFile == null"
        GetBinding["lValueType.getBindingSupers()"]
        HasBinding{"BindingSuperContainer?"}
        GetLikely["getMostLikelyAnonymousType()"]
        ForceDelegate2["inferredJavaType.forceDelegate(bestGuess)"]
        UseOriginal["Use original anonymous type"]
    end
    
    Start --> LoadClass
    
    LoadClass -->|Available| GetBase
    GetBase --> ForceDelegate1
    
    LoadClass -->|Unavailable| GetBinding
    GetBinding --> HasBinding
    HasBinding -->|Yes| GetLikely
    GetLikely --> ForceDelegate2
    HasBinding -->|No| UseOriginal
```

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:157-185]()

### BindingSuperContainer Strategy

When the `ClassFile` is unavailable, `BindingSuperContainer.getMostLikelyAnonymousType()` implements a heuristic to determine the most appropriate reference type:

[src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java:64-92]()

**Algorithm**:
1. Get ordered list of supertypes from `boundSuperClasses` (stored in DFS order).
2. Index 0 is the identity (the anonymous type itself).
3. Index 1 is the direct superclass.
4. If superclass is `Object`, use index 2 (first interface) instead.
5. If no suitable candidate exists, fall back to the original type.

**Example**:
```
Anonymous class: MyClass$1
Hierarchy: [MyClass$1, Object, Runnable, Serializable]
Selected: Runnable (first interface, since super is Object)
```

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java:64-92]()

## Var Eligibility (Java 10+)

Starting with Java 10, anonymous classes can be assigned to `var` variables, allowing access to members defined only in the anonymous class body:

```java
var x = new Object() {
    int bob = 3;
};
x.bob; // Valid in Java 10+
```

### Detection and Marking

```mermaid
graph LR
    CheckVersion["classFile.getClassFileVersion()"]
    IsJava10{">= JAVA_10?"}
    ShallowMark["inferredJavaType.shallowSetCanBeVar()"]
    Later["Later: confirmVarIfPossible()"]
    
    CheckVersion --> IsJava10
    IsJava10 -->|Yes| ShallowMark
    ShallowMark --> Later
```

[src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:173-175]()

**Implementation Details**:

The `InferredJavaType` tracks var eligibility through internal methods:
- `shallowSetCanBeVar()`: Initial marking during construction collection. [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:106-107]()
- `confirmVarIfPossible()`: Final confirmation after type resolution. [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:108-109]()

**Why shallow marking?** The initial marking is "shallow" because the type inference system may still delegate the type to another `InferredJavaType` instance during clash resolution or transformation. The confirmation happens later after all type delegations are resolved.

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:106-109](), [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:173-175]()

## Constructor Rewriting

Anonymous class constructors always call a superclass constructor. In the decompiled output, this super call is redundant because the anonymous class declaration includes the superclass implicitly.

### AnonymousClassConstructorRewriter

This Op04 rewriter removes the initial `super()` call from anonymous class constructors:

```mermaid
graph TB
    Traverse["Traverse expressions"]
    FindAnon{"ConstructorInvokationAnonymousInner?"}
    GetClass["classFile = expr.getClassFile()"]
    HasClass{"classFile != null?"}
    
    ForEachCtor["For each constructor in classFile"]
    GetBlock["Get Block from Op04StructuredStatement"]
    
    IterStmts["Iterate block statements"]
    SkipComment["Skip StructuredComment"]
    CheckExpr{"StructuredExpressionStatement?"}
    IsSuper{"Expression is SuperFunctionInvokation?"}
    NopOut["stmCont.nopOut()"]
    Break["Break (only remove first)"]
    
    Traverse --> FindAnon
    FindAnon -->|Yes| GetClass
    GetClass --> HasClass
    HasClass -->|Yes| ForEachCtor
    ForEachCtor --> GetBlock
    GetBlock --> IterStmts
    IterStmts --> SkipComment
    SkipComment --> CheckExpr
    CheckExpr -->|Yes| IsSuper
    IsSuper -->|Yes| NopOut
    NopOut --> Break
    
    FindAnon -->|No| Traverse
    HasClass -->|No| Traverse
    CheckExpr -->|No| Break
    IsSuper -->|No| Break
```

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AnonymousClassConstructorRewriter.java:20-52]()

### Rewriting Process

[src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AnonymousClassConstructorRewriter.java:27-46]()

**Key Points**:
1. Only processes `ConstructorInvokationAnonymousInner` expressions.
2. Requires the `ClassFile` to be loaded.
3. Examines all constructors in the anonymous class using `classFile.getConstructors()`.
4. Removes only the **first** `SuperFunctionInvokation` in each constructor.
5. Ignores `StructuredComment` statements when searching.
6. Breaks after removing the first super call (to avoid removing legitimate super calls in nested blocks).

**Why is this necessary?** The bytecode for anonymous classes always includes an explicit super constructor call. However, in Java source syntax, the super call is implicit in the anonymous class declaration.

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AnonymousClassConstructorRewriter.java:27-46]()

## Integration with Output System

Anonymous classes are dumped inline at their usage site rather than as separate class declarations.

### Output Delegation Chain

```mermaid
graph TB
    CIAnon["ConstructorInvokationAnonymousInner"]
    DumpInner["dumpInner(Dumper d)"]
    ImproveProto["improveMethodPrototype(d)"]
    
    subgraph "Prototype Resolution"
        GetCP["Get ConstantPool"]
        LoadAnon["Load anonymousClassFile"]
        GetMethod["classFile.getMethodByPrototype()"]
        UseProto["Use improved prototype or original"]
    end
    
    CFDAnon["ClassFileDumperAnonymousInner"]
    DumpWithArgs["dumpWithArgs(classFile, prototype, args, ...)"]
    
    RemoveCarriage["d.removePendingCarriageReturn()"]
    
    CIAnon --> DumpInner
    DumpInner --> ImproveProto
    ImproveProto --> GetCP
    GetCP --> LoadAnon
    LoadAnon --> GetMethod
    GetMethod --> UseProto
    
    UseProto --> CFDAnon
    CFDAnon --> DumpWithArgs
    DumpWithArgs --> RemoveCarriage
```

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java:75-107]()

### Method Prototype Improvement

[src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java:87-107]()

The `improveMethodPrototype` method attempts to refine the constructor's method prototype by:
1. Loading the anonymous class via the `ConstantPool`'s `DCCommonState`.
2. Looking up the actual constructor in the loaded `ClassFile` using `classFile.getMethodByPrototype(prototype)`.
3. Using the refined `MethodPrototype` if available.

This improves the display of hidden arguments (like `outer this`) and parameter names.

### Special Handling for Enums

Anonymous enum constant bodies (e.g., `RED { void color() {} }`) use a different dumping method:

[src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java:109-116]()

The `dumpForEnum` method:
- Skips the first two arguments (enum name and ordinal, which are synthetic).
- Uses `args.subList(2, args.size())` to pass only user-defined arguments.
- Calls `ClassFileDumperAnonymousInner.dumpWithArgs` with the `isEnum` flag set to `true`.

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java:109-116]()

## Anonymous Class Usage Tracking

The `AnonymousClassUsage` object tracks which anonymous classes are used in a method, enabling proper dumping and preventing duplicate output.

### Tracking Mechanism

```mermaid
graph LR
    subgraph "During Construction Condensation"
        Note1["anonymousClassUsage.note(classFile, ctor)"]
    end
    
    subgraph "Method-Scoped Classes"
        NoteMethod["anonymousClassUsage.noteMethodClass(cls, cis)"]
        MarkUsed["method.markUsedLocalClassType(lValueType)"]
    end
    
    subgraph "Later: Output Generation"
        Retrieve["Retrieve tracked anonymous classes"]
        Dump["Dump each class inline"]
    end
    
    Note1 --> Retrieve
    NoteMethod --> Retrieve
    MarkUsed --> Retrieve
    Retrieve --> Dump
```

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:159-215]()

### Method-Scoped vs Anonymous

CFR distinguishes between:
- **Anonymous classes**: `isAnonymousClass() == true`, no explicit name.
- **Method-scoped classes**: `isMethodScopedClass() == true`, has a name but defined within a method.

Both are tracked similarly, but method-scoped classes receive additional marking:

[src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:206-215]()

Method-scoped classes:
1. Call `method.markUsedLocalClassType(lValueType)` to track the type.
2. Call `anonymousClassUsage.noteMethodClass(cls, cis)` to associate with the constructor.
3. Are often dumped as nested class declarations rather than inline, though they use the same collection infrastructure.

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java:103-118](), [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:206-215]()

## Complete Processing Example

To illustrate the entire flow, consider this Java source:

```java
Runnable r = new Runnable() {
    public void run() {
        System.out.println("Hello");
    }
};
```

### Step-by-Step Processing

| Stage | Action | Code Location |
|-------|--------|---------------|
| **Op03** | Detect `new MyClass$1()` and `invokespecial <init>` | Op03 analysis |
| **Collection** | `CreationCollector.collectConstruction()` identifies constructor call | [CreationCollector.java:78-104]() |
| **Wrapping** | Create `ConstructorInvokationAnonymousInner` | [CreationCollector.java:146-156]() |
| **Base Inference** | `ClassFile.getAnonymousTypeBase()` returns `Runnable` | [CreationCollector.java:164]() |
| **Type Delegation** | `inferredJavaType.forceDelegate()` to the base type | [CreationCollector.java:165]() |
| **Var Check** | If Java 10+, mark as var-eligible | [CreationCollector.java:173-175]() |
| **Op04** | `AnonymousClassConstructorRewriter` removes `super()` from `MyClass$1` constructor | [AnonymousClassConstructorRewriter.java:41]() |
| **Output** | `ClassFileDumperAnonymousInner.dumpWithArgs()` generates inline class body | [ConstructorInvokationAnonymousInner.java:82]() |

**Result**: The decompiled output shows `new Runnable() { ... }` with the correct inferred type and no redundant `super()` call.

**Sources**: [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java:109-255](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AnonymousClassConstructorRewriter.java:20-52]()

---

# Page: Structured Statement System

# Structured Statement System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredScope.java](src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredScope.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java](src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/AbstractStructuredStatement.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/AbstractStructuredStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredIter.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredIter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/placeholder/AbstractPlaceholder.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/placeholder/AbstractPlaceholder.java)

</details>



## Purpose and Scope

The Structured Statement System represents the final intermediate representation (Op04) in CFR's decompilation pipeline. After bytecode has been transformed through Op01, Op02, and Op03 stages, the Op04 stage produces properly nested, hierarchical statements that directly map to Java source code constructs. This system defines the `StructuredStatement` interface and its implementations, which form a tree structure representing control flow blocks, loops, conditionals, and other Java statements ready for output generation.

For information about the preceding transformation stages, see [Bytecode Analysis Pipeline](#4). For details on how these statements are converted to text output, see [Output Generation](#9).

---

## StructuredStatement Interface

The `StructuredStatement` interface defines the contract that all structured statement types must implement. It serves as the foundation for the Op04 representation and provides methods for transformation, scope management, and code generation.

### Core Interface Contract

```mermaid
graph TB
    StructuredStatement["StructuredStatement<br/>(Interface)"]
    
    subgraph "Container Management"
        GetContainer["getContainer()<br/>Op04StructuredStatement"]
        SetContainer["setContainer(container)"]
    end
    
    subgraph "Block Hierarchy"
        ClaimBlock["claimBlock(innerBlock, blockId, blocks)"]
        InformBlock["informBlockHeirachy(blockIds)"]
        GetBreakable["getBreakableBlockOrNull()"]
    end
    
    subgraph "Transformation"
        TransformChildren["transformStructuredChildren(transformer, scope)"]
        TransformReverse["transformStructuredChildrenInReverse(...)"]
        RewriteExprs["rewriteExpressions(rewriter)"]
    end
    
    subgraph "Scope Management"
        TraceScope["traceLocalVariableScope(discoverer)"]
        MarkCreator["markCreator(scopedEntity, hint)"]
        AlwaysDefines["alwaysDefines(scopedEntity)"]
        CanDefine["canDefine(scopedEntity, cache)"]
    end
    
    subgraph "Properties"
        IsStructured["isProperlyStructured()"]
        IsRecursive["isRecursivelyStructured()"]
        IsScopeBlock["isScopeBlock()"]
        SupportsBreak["supportsBreak()"]
        SupportsContinue["supportsContinueBreak()"]
    end
    
    subgraph "Output"
        Dump["dump(dumper)"]
        Linearize["linearizeInto(out)"]
        CollectTypes["collectTypeUsages(collector)"]
    end
    
    StructuredStatement --> GetContainer
    StructuredStatement --> SetContainer
    StructuredStatement --> ClaimBlock
    StructuredStatement --> InformBlock
    StructuredStatement --> GetBreakable
    StructuredStatement --> TransformChildren
    StructuredStatement --> TransformReverse
    StructuredStatement --> RewriteExprs
    StructuredStatement --> TraceScope
    StructuredStatement --> MarkCreator
    StructuredStatement --> AlwaysDefines
    StructuredStatement --> CanDefine
    StructuredStatement --> IsStructured
    StructuredStatement --> IsRecursive
    StructuredStatement --> IsScopeBlock
    StructuredStatement --> SupportsBreak
    StructuredStatement --> SupportsContinue
    StructuredStatement --> Dump
    StructuredStatement --> Linearize
    StructuredStatement --> CollectTypes
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:21-80]()

### Key Interface Methods

For details, see [StructuredStatement Interface](#11.1).

| Method | Purpose |
|--------|---------|
| `getContainer()` / `setContainer()` | Links statement to its containing `Op04StructuredStatement` wrapper [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:23-25]() |
| `claimBlock()` | Called during nesting to claim child blocks when entering a scope [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:27-27]() |
| `transformStructuredChildren()` | Recursively applies transformers to child statements [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:31-31]() |
| `rewriteExpressions()` | Applies expression-level transformations [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:36-36]() |
| `traceLocalVariableScope()` | Discovers variable declarations and usage for proper scoping [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:52-52]() |
| `markCreator()` | Marks this statement as the declaration point for a variable [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:54-54]() |
| `isScopeBlock()` | Returns true if this statement introduces a new variable scope [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:64-64]() |
| `linearizeInto()` | Flattens the statement tree into a linear sequence for output [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:50-50]() |
| `dump()` | Generates the final Java source code representation (via `Dumpable`) [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:21-21]() |

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:21-80]()

---

## Block and Nesting

The `Block` class is the primary container for a sequence of structured statements and represents Java's `{ }` block syntax. It manages the containment hierarchy of `Op04StructuredStatement` objects.

For details, see [Block and Nesting](#11.2).

### Block Structure and Operations

```mermaid
graph TB
    Block["Block"]
    
    subgraph "State"
        ContainedStmts["containedStatements<br/>LinkedList&lt;Op04StructuredStatement&gt;"]
        Indenting["indenting: boolean<br/>Whether to output braces"]
        BlockId["blockIdentifier: BlockIdentifier<br/>Optional label"]
    end
    
    subgraph "Operations"
        AddStatement["addStatement(stm)"]
        RemoveLast["removeLastContinue(block)<br/>removeLastGoto()<br/>removeLastNVReturn()"]
        GetLast["getLast()<br/>Returns last non-comment statement"]
        FlattenOthers["flattenOthersIn()"]
    end
    
    Block --> ContainedStmts
    Block --> Indenting
    Block --> BlockId
    Block --> AddStatement
    Block --> RemoveLast
    Block --> GetLast
    Block --> FlattenOthers
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:30-161]()

### Key Block Features
- **Containment:** Blocks hold a `LinkedList` of `Op04StructuredStatement` wrappers [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:34-34]().
- **Flattening:** `flattenOthersIn()` collapses nested blocks that don't require explicit braces [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:63-80]().
- **Linearization:** Blocks linearize by adding a `BeginBlock` marker, their children, and an `EndBlock` marker [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:487-493]().

---

## Variable Scope Discovery

The structured statement system participates in variable scope discovery through the `LValueScopeDiscoverer` visitor pattern. This process determines where variables should be declared in the final source code.

For details, see [Variable Scope Discovery](#11.3).

### Discovery Mechanism

```mermaid
graph TB
    Discoverer["LValueScopeDiscoverer"]
    
    subgraph "Structured Entity Space"
        Block_trace["Block.traceLocalVariableScope()"]
        For_trace["StructuredFor.traceLocalVariableScope()"]
        Iter_trace["StructuredIter.traceLocalVariableScope()"]
        Assign_trace["StructuredAssignment.traceLocalVariableScope()"]
    end
    
    subgraph "Scope Actions"
        EnterBlock["scopeDiscoverer.enterBlock(this)"]
        LeaveBlock["scopeDiscoverer.leaveBlock(this)"]
        MarkCreator["stmt.markCreator(lvalue, hint)"]
    end
    
    Discoverer --> Block_trace
    Block_trace --> EnterBlock
    Block_trace --> LeaveBlock
    
    Discoverer --> MarkCreator
    MarkCreator --> StructuredAssignment["StructuredAssignment.markCreator()"]
    MarkCreator --> StructuredFor["StructuredFor.markCreator()"]
```

**Sources:** 
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:496-504]()
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java:108-146]()
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java:83-103]()

### Creator Marking
- **Assignment:** `StructuredAssignment` can be marked as a creator, which changes its output from `x = 1` to `int x = 1` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java:63-71]().
- **For Loops:** `StructuredFor` and `StructuredIter` are scope blocks [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java:87-89]() and often declare their own loop variables within the `for(...)` header [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java:63-83]().
- **Placement:** If a variable is discovered to be local to a `Block`, the discoverer calls `markCreator` on the block, which may insert a `StructuredDefinition` at the top of the block [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:510-521]().

---

## Loop and Control Flow Statements

The system includes specialized statements for Java control flow constructs.

### Loop Statements
- **StructuredFor:** Represents `for(init; cond; update)` loops [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java:32-46]().
- **StructuredIter:** Represents enhanced `for(var : iterable)` loops [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredIter.java:20-30]().
- **StructuredWhile/Do:** Standard loop constructs (not shown in provided snippets but part of the hierarchy).

### Simple Statements
- **StructuredAssignment:** Represents variable assignments [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java:26-44]().
- **AbstractPlaceholder:** Base for non-code markers like `BeginBlock` and `EndBlock` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/placeholder/AbstractPlaceholder.java:23-23]().

**Sources:** 
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java:32-46]()
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredIter.java:20-30]()
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java:26-44]()

---

# Page: StructuredStatement Interface

# StructuredStatement Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredScope.java](src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredScope.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java](src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/AbstractStructuredStatement.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/AbstractStructuredStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/AbstractUnStructuredStatement.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/AbstractUnStructuredStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredIter.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredIter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/placeholder/AbstractPlaceholder.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/placeholder/AbstractPlaceholder.java)

</details>



## Purpose and Scope

The `StructuredStatement` interface is the fundamental abstraction for all structured statements in CFR's Op04 stage of the decompilation pipeline. It defines the contract for representing Java control flow constructs (loops, conditionals, blocks, assignments, etc.) in a hierarchical, properly nested structure suitable for code generation. This interface provides methods for transformation, scope analysis, expression rewriting, and the critical "block claiming" algorithm that establishes parent-child relationships during nested block construction.

For information about the transformation pipeline that produces these structured statements, see [Bytecode Analysis Pipeline](#4). For details on how structured statements are converted to output, see [Output Generation](#9).

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:1-80]()

---

## Interface Contract Overview

The `StructuredStatement` interface extends four base interfaces and defines approximately 30 methods grouped into several functional categories:

| Category | Key Methods | Purpose |
| :--- | :--- | :--- |
| **Container Management** | `getContainer()`, `setContainer()` | Bidirectional link to the `Op04StructuredStatement` wrapper. |
| **Hierarchy Management** | `claimBlock()`, `informBlockHeirachy()` | Establishes parent-child relationships during block construction. |
| **Transformation** | `transformStructuredChildren()`, `transformStructuredChildrenInReverse()` | Applies visitors (`StructuredStatementTransformer`) to the tree. |
| **Expression Rewriting** | `rewriteExpressions()` | Delegates expression-level transformations to `ExpressionRewriter`. |
| **Variable Scope** | `traceLocalVariableScope()`, `markCreator()`, `canDefine()` | Tracks variable usage and determines declaration placement. |
| **Query Methods** | `isProperlyStructured()`, `isScopeBlock()`, `supportsBreak()` | Inspects statement properties for analysis passes. |
| **Linearization** | `linearizeInto()` | Flattens the hierarchy into a sequential list of statements. |

Title: StructuredStatement Interface Hierarchy
```mermaid
graph TB
    subgraph "Base Interfaces"
        Dumpable["Dumpable<br/>dump(Dumper)"]
        TypeUsageCollectable["TypeUsageCollectable<br/>collectTypeUsages()"]
        HasByteCodeLoc["HasByteCodeLoc<br/>getLoc(), getCombinedLoc()"]
        Matcher["Matcher&lt;StructuredStatement&gt;<br/>match()"]
    end
    
    StructuredStatement["StructuredStatement Interface"]
    
    subgraph "Method Categories"
        Container["Container Management<br/>getContainer()<br/>setContainer()"]
        Hierarchy["Block Hierarchy<br/>claimBlock()<br/>informBlockHeirachy()"]
        Transform["Transformation<br/>transformStructuredChildren()<br/>transformStructuredChildrenInReverse()"]
        Rewrite["Expression Rewriting<br/>rewriteExpressions()"]
        Scope["Variable Scope<br/>traceLocalVariableScope()<br/>markCreator()<br/>canDefine()<br/>alwaysDefines()"]
        Query["Query Methods<br/>isProperlyStructured()<br/>isRecursivelyStructured()<br/>getBreakableBlockOrNull()<br/>isScopeBlock()"]
        Linearize["Linearization<br/>linearizeInto()"]
    end
    
    Dumpable --> StructuredStatement
    TypeUsageCollectable --> StructuredStatement
    HasByteCodeLoc --> StructuredStatement
    Matcher --> StructuredStatement
    
    StructuredStatement --> Container
    StructuredStatement --> Hierarchy
    StructuredStatement --> Transform
    StructuredStatement --> Rewrite
    StructuredStatement --> Scope
    StructuredStatement --> Query
    StructuredStatement --> Linearize
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:21-80]()

---

## Implementation Hierarchy

CFR provides a base abstract class and multiple concrete implementations organized by statement type.

Title: StructuredStatement Class Hierarchy
```mermaid
graph TB
    Interface["StructuredStatement<br/>(Interface)"]
    
    Abstract["AbstractStructuredStatement<br/>Default implementations"]
    Placeholder["AbstractPlaceholder<br/>Special placeholders"]
    
    subgraph "Block Statements"
        Block["Block<br/>Contains multiple statements"]
        BeginBlock["BeginBlock<br/>Linearization marker"]
        EndBlock["EndBlock<br/>Linearization marker"]
    end
    
    subgraph "Control Flow"
        StructuredFor["StructuredFor<br/>for loops"]
        StructuredIter["StructuredIter<br/>for-each loops"]
        StructuredWhile["StructuredWhile<br/>while/do-while"]
        StructuredIf["StructuredIf<br/>if/else"]
        StructuredSwitch["StructuredSwitch<br/>switch/case"]
    end
    
    subgraph "Simple Statements"
        StructuredAssignment["StructuredAssignment<br/>Assignments"]
        StructuredDefinition["StructuredDefinition<br/>Variable declarations"]
        StructuredReturn["StructuredReturn<br/>return statements"]
    end
    
    Interface --> Abstract
    Interface --> Placeholder
    
    Abstract --> Block
    Abstract --> StructuredFor
    Abstract --> StructuredIter
    Abstract --> StructuredAssignment
    
    Placeholder --> BeginBlock
    Placeholder --> EndBlock
```

**Sources:** 
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/AbstractStructuredStatement.java:23-162]()
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:30]()
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java:32]()
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredIter.java:20]()
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java:26]()
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/placeholder/AbstractPlaceholder.java:23]()

---

## Container and Scope Management

### Op04StructuredStatement Wrapper
Every `StructuredStatement` has a bidirectional relationship with its `Op04StructuredStatement` container [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/AbstractStructuredStatement.java:25-50](). The container provides access to the statement's position in the program via `InstrIndex` and its context within the control flow graph [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:23-25]().

### StructuredScope
The `StructuredScope` class tracks the traversal context during transformation and analysis [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredScope.java:14-16](). It maintains a stack of `AtLevel` objects that store the current statement and the index of the next statement at that level [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredScope.java:122-130]().

Key capabilities of `StructuredScope`:
*   **Preceding Context**: `getPrecedingInblock` allows looking back at statements already processed in the current block [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredScope.java:29-40]().
*   **Fallthrough Analysis**: `getNextFallThrough` determines where execution will go if the current statement finishes normally [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredScope.java:75-98]().
*   **Last Statement Detection**: `statementIsLast` checks if a statement is the final one in its enclosing scope, which is critical for dropping redundant `break` or `return` statements [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredScope.java:111-120]().

**Sources:** 
- [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredScope.java:1-136]()
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/AbstractStructuredStatement.java:43-50]()

---

## Transformation System

The transformation system applies `StructuredStatementTransformer` visitors to the statement tree. This is used for cleanup passes, resugaring, and structural optimizations.

### Traversal Logic
Most statements implement `transformStructuredChildren` to pass the transformer down to their nested components. For example, a `Block` iterates through its `containedStatements` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:34](), updating the scope's "next" pointer as it goes [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:417-423]().

Unstructured statements (placeholders used during Op03 → Op04 conversion) do not support child transformation as they are considered "improperly structured" [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/AbstractUnStructuredStatement.java:25-35]().

**Sources:** 
- [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java:31-33]()
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:417-423]()
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/AbstractUnStructuredStatement.java:25-35]()

---

## Variable Scope and Creation

The variable scope system determines where variables should be declared (`markCreator`) and tracks their lifetimes via `LValueScopeDiscoverer`.

### Creation Marking
Statements like `StructuredAssignment` and `StructuredFor` can act as "creators" for local variables.
*   **StructuredAssignment**: If `markCreator` is called, it sets the `creator` flag [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java:97](). When dumped, it will include the type declaration (e.g., `int x = 1;` instead of `x = 1;`) [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java:63-66]().
*   **StructuredFor**: If the loop variable is declared within the `for` init section, `isCreator` is set to true [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java:145]().

### Scope Discovery
The `traceLocalVariableScope` method is responsible for visiting all expressions within a statement to collect used `LValue`s [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java:83-87](). For block-level statements like `StructuredFor`, this involves entering a new scope block in the discoverer [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java:111-136]().

Title: Variable Scope Discovery Logic
```mermaid
graph TD
    Start["LValueScopeDiscoverer<br/>initiates traversal"]
    
    subgraph "Block Scope Handling"
        Enter["scopeDiscoverer.enterBlock(this)"]
        Mark["scopeDiscoverer.mark(statement)"]
        Process["scopeDiscoverer.processOp04Statement()"]
        Leave["scopeDiscoverer.leaveBlock(this)"]
    end
    
    subgraph "Assignment Analysis"
        CollectUsed["rvalue.collectUsedLValues()"]
        CollectAssign["lvalue.collectLValueAssignments()"]
    end
    
    Start --> Enter
    Enter --> Mark
    Mark --> Process
    Process --> CollectUsed
    Process --> CollectAssign
    Process --> Leave
```

**Sources:** 
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java:62-71]()
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java:90-103]()
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java:108-136]()
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:496-504]()

---

## Block Operations

The `Block` class is the primary container for sequential `Op04StructuredStatement` objects. It includes specialized logic for cleaning up control flow.

### Control Flow Cleanup
*   **Continue/Return Removal**: `removeLastContinue` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:106]() and `removeLastNVReturn` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:122]() are used to strip redundant statements that occur at the end of a block where execution would naturally fall through or return anyway.
*   **Flattening**: `flattenOthersIn` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:63]() merges nested blocks into the parent if the child block has no label and is not required for indentation (folding).

### Linearization
Linearization converts the tree into a flat list, inserting `BeginBlock` and `EndBlock` placeholders [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:487-493](). This is required for passes that operate on a sequential instruction stream rather than a tree.

**Sources:** 
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:63-80]()
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:106-140]()
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:487-493]()
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/placeholder/BeginBlock.java:1-10]()
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/placeholder/EndBlock.java:1-10]()

---

# Page: Block and Nesting

# Block and Nesting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/AssertionJumps.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/AssertionJumps.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AssertRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AssertRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchExpressionRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchExpressionRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/PreconditionAssertRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/transformers/PreconditionAssertRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/SwitchExpression.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/SwitchExpression.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java](src/org/benf/cfr/reader/bytecode/analysis/structured/StructuredStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/AbstractStructuredStatement.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/AbstractStructuredStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssert.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssert.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredBreak.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredBreak.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredCase.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredCase.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredComment.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredComment.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredContinue.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredContinue.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredExpressionYield.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredExpressionYield.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredIf.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredIf.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredIter.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredIter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredReturn.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredReturn.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredSynchronized.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredSynchronized.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredThrow.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredThrow.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/placeholder/AbstractPlaceholder.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/placeholder/AbstractPlaceholder.java)

</details>



This page documents the `Block` class and the block nesting system in CFR's Op04 structured statement representation. It covers how CFR creates hierarchical block structures to represent Java's nested scoping constructs (braces, loops, try-catch, etc.).

For information about the overall StructuredStatement interface, see [StructuredStatement Interface](#11.1). For information about variable scope discovery within blocks, see [Variable Scope Discovery](#11.3).

---

## Purpose and Role

The `Block` class is the fundamental container in CFR's structured statement hierarchy. It represents any sequence of statements enclosed in curly braces in Java source code, including:

- Method bodies
- Loop bodies (`while`, `for`, `do-while`)
- Conditional branches (`if`, `else`)
- Try-catch-finally blocks
- Switch case bodies
- Labeled statement blocks
- Anonymous scopes

Blocks are responsible for:
1. **Containment**: Holding a sequence of `Op04StructuredStatement` objects [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:34]().
2. **Hierarchy**: Creating parent-child relationships between nested scopes [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:417-433]().
3. **Formatting**: Determining whether to indent and add braces in output [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:541-574]().
4. **Scope**: Defining variable visibility boundaries by implementing `isScopeBlock()` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:412-414]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:27-601]()

---

## Block Class Structure

### Core Fields

The `Block` class maintains three essential fields:

| Field | Type | Purpose |
|-------|------|---------|
| `containedStatements` | `LinkedList<Op04StructuredStatement>` | Sequential list of statements in this block [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:34]() |
| `indenting` | `boolean` | Whether to render with braces and indentation [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:35]() |
| `blockIdentifier` | `BlockIdentifier` | Optional label for named breaks/continues [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:36]() |

**Block Entity Relationship**
Title: Block Containment and Op04 Graph Entity Space
```mermaid
graph TD
    Block["Block (org.benf.cfr.reader.bytecode.analysis.structured.statement.Block)"]
    ContainedStmts["containedStatements<br/>LinkedList&lt;Op04StructuredStatement&gt;"]
    Indenting["indenting<br/>boolean"]
    BlockId["blockIdentifier<br/>BlockIdentifier"]
    
    Block --> ContainedStmts
    Block --> Indenting
    Block --> BlockId
    
    ContainedStmts --> Stmt1["Op04StructuredStatement"]
    ContainedStmts --> Stmt2["Op04StructuredStatement"]
    ContainedStmts --> Stmt3["Op04StructuredStatement"]
    
    Stmt1 --> InnerStmt1["StructuredStatement<br/>(StructuredAssignment, StructuredIf, etc.)"]
    Stmt2 --> InnerStmt2["StructuredStatement"]
    Stmt3 --> InnerStmt3["StructuredStatement"]
```

Sources: [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:30-36]()

### Constructors

The `Block` class provides multiple constructors for different initialization patterns:

- **Single Statement**: Creates a block containing one statement [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:38-45]().
- **Statement List**: Creates a block with a list of statements and indenting flag [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:47-49]().
- **Labeled Block**: Creates a block with a `BlockIdentifier` for labeled breaks [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:51-56]().

Static factory methods provide convenient creation:
- `getEmptyBlock(boolean indenting)`: Creates an empty block [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:86-88]().
- `getBlockFor(boolean indenting, StructuredStatement... statements)`: Wraps statements in a block [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:90-96]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:38-96]()

---

## Indenting and Formatting

### Indenting Blocks

Blocks can be **indenting** or **non-indenting**:

- **Indenting blocks** render with curly braces and indent their contents.
- **Non-indenting blocks** are used for grouping without creating visual structure (e.g., method level containers).

The `isIndenting()` and `canFoldUp()` methods determine whether braces are needed [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:528-538]().

Title: Indentation and Brace Rendering Logic
```mermaid
graph LR
    Block["Block"]
    HasLabel{"Has BlockIdentifier<br/>with foreign references?"}
    IsIndenting{"indenting == true?"}
    RenderBraces["Render with { }"]
    NoRender["No braces"]
    
    Block --> HasLabel
    HasLabel -->|Yes| RenderBraces
    HasLabel -->|No| IsIndenting
    IsIndenting -->|Yes| RenderBraces
    IsIndenting -->|No| NoRender
```

Sources: [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:528-538](), [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:541-574]()

### Dumping Output

The `dump(Dumper dumper)` method handles rendering [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:541-574]():

1. If the block has a `BlockIdentifier` with foreign references, outputs a label (e.g., `label123:`) [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:543-549]().
2. If indenting, outputs opening brace `{` and increases indent [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:551-561]().
3. Recursively dumps all contained statements via `stm.dump(dumper)` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:565-567]().
4. If indenting, decreases indent and outputs closing brace `}` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:569-573]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:541-574]()

---

## Containment and Hierarchy

### Statement Container

The `containedStatements` field is a `LinkedList` that maintains the sequential order of statements within the block. This structure supports sequential access and nested structure where each statement can itself be a `Block` or other structured construct.

Title: Nested Block Hierarchy in Natural vs Code Space
```mermaid
graph TB
    MethodBlock["Method Body Block<br/>(indenting=false)"]
    
    Stmt1["StructuredAssignment"]
    IfBlock["StructuredIf"]
    LoopBlock["StructuredFor"]
    Return["StructuredReturn"]
    
    IfThenBlock["Block (if body)<br/>(indenting=true)"]
    LoopBodyBlock["Block (loop body)<br/>(indenting=true)"]
    
    IfStmt1["StructuredAssignment"]
    LoopStmt1["StructuredAssignment"]
    LoopStmt2["StructuredIf"]
    
    MethodBlock --> Stmt1
    MethodBlock --> IfBlock
    MethodBlock --> LoopBlock
    MethodBlock --> Return
    
    IfBlock --> IfThenBlock
    LoopBlock --> LoopBodyBlock
    
    IfThenBlock --> IfStmt1
    LoopBodyBlock --> LoopStmt1
    LoopBodyBlock --> LoopStmt2
```

Sources: [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:34](), [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java:39-46](), [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredAssignment.java:32-37]()

### Block Operations

#### Flattening Nested Blocks

The `flattenOthersIn()` method removes unnecessary nesting by folding up child blocks that can be merged with their parent [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:63-80]():

The algorithm iterates through contained statements. When it finds a `Block` that `canFoldUp()` (non-indenting and no labeled block identifier), it removes the child block and inserts its statements directly into the parent using a `ListIterator` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:71-76]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:63-80](), [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:528-538]()

#### Combining Inlineable Statements

The `combineInlineable()` method merges statements marked as inlineable [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:208-236]():

1. Checks if any contained statements have `inlineable() == true` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:214]().
2. For each inlineable statement, calls `getInline()` to get the replacement [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:217]().
3. If the replacement is a `Block`, extracts all statements from that block into the current list [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:220-224]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:208-236](), [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/AbstractStructuredStatement.java:139-141]()

---

## Labeled Blocks and Control Flow

### BlockIdentifier and Labeled Breaks

Some blocks have an associated `BlockIdentifier`, enabling labeled `break` and `continue` statements. A `BlockIdentifier` has "foreign references" when break/continue statements from inner scopes target it [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/BlockIdentifier.java:1-50]().

Labeled statements like `StructuredBreak` use the `breakBlock` field to identify the target [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredBreak.java:23-31]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:36](), [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredBreak.java:23-31](), [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:543-549]()

### Extracting Labeled Blocks

The `extractLabelledBlocks()` method processes `UnstructuredAnonBreakTarget` markers and creates labeled block structures [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:246-308]():

1. Iterates through statements in reverse order.
2. When it finds an `UnstructuredAnonBreakTarget`:
   - Extracts preceding statements into a new nested `Block`.
   - Replaces anonymous break markers with `StructuredBreak` targeting the label.
3. If no breaks are found targeting the label, the nested block is made non-indenting [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:298-301]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:246-308]()

---

## Try-Catch Block Combination

The `combineTryCatch()` method merges sequential try, catch, and finally statements into complete try-catch-finally constructs [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:310-409]():

1. Locates `StructuredTry` statements [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:318]().
2. Scans subsequent statements for `StructuredCatch` blocks with matching `tryBlockIdentifier` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:335-342]().
3. Integrates matching catches via `tryStatement.addCatch(catchStatement)` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:365]().
4. Attaches any following `StructuredFinally` via `tryStatement.setFinally(finallyStatement)` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:389]().
5. Nops out the integrated statements to remove them from the flat list [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:400]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:310-409]()

---

## Scope and Variable Management

### Scope Block Interface

The `Block` class implements `isScopeBlock()` returning `true` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:412-414](), indicating it defines a variable visibility boundary. Other scope-creating statements include:
- `StructuredFor` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredFor.java:87-89]()
- `StructuredIter` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/StructuredIter.java:55-57]()

### Variable Scope Tracing

The `traceLocalVariableScope(LValueScopeDiscoverer scopeDiscoverer)` method implements scope discovery [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:496-504]():

1. Calls `scopeDiscoverer.enterBlock(this)` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:497]().
2. Iterates through statements, calling `scopeDiscoverer.processOp04Statement(stm)` on each [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:501]().
3. Calls `scopeDiscoverer.leaveBlock(this)` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:503]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:496-504](), [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LValueScopeDiscoverer.java:1-100]()

### Variable Declaration Placement

When a variable needs to be declared, `markCreator()` is called [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:510-521]():

1. Creates a `StructuredDefinition` for the variable [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:511]().
2. If a hint statement is provided, inserts the definition before it [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:514-517]().
3. Otherwise, adds it at the block start using `addFirst()` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:519]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:510-521]()

---

## Transformation and Linearization

### Linearization

The `linearizeInto(List<StructuredStatement> out)` method flattens the nested structure into a linear list using placeholders [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:487-493]():

1. Adds a `BeginBlock` placeholder [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:488]().
2. Recursively linearizes contained statements via `stm.linearizeStatementsInto(out)` [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:490]().
3. Adds an `EndBlock` placeholder [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:492]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:487-493](), [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/placeholder/AbstractPlaceholder.java:23-27]()

### Transformation

The `transformStructuredChildren()` method applies `StructuredStatementTransformer` to all contained statements [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:417-423]():

```java
for (Op04StructuredStatement statement : containedStatements) {
    scope.setNextAtThisLevel(getNextAfter(x, true));
    statement.transform(transformer, scope);
}
```

This ensures that transformations (like `SwitchExpressionRewriter` or `AssertRewriter`) visit every nested statement in the block hierarchy [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchExpressionRewriter.java:105-127](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AssertRewriter.java:146-155]().

Sources: [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/Block.java:417-423](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SwitchExpressionRewriter.java:105-127]()

---

# Page: Variable Scope Discovery

# Variable Scope Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalCondenser.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/ConditionalCondenser.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/InstanceofMatchTidyingRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/InstanceofMatchTidyingRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/InstanceOfExpressionDefining.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/InstanceOfExpressionDefining.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/AbstractLValueScopeDiscoverer.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/AbstractLValueScopeDiscoverer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LValueScopeDiscoverImpl.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LValueScopeDiscoverImpl.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LValueScopeDiscoverer.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LValueScopeDiscoverer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LocalClassScopeDiscoverImpl.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LocalClassScopeDiscoverImpl.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/ScopeDiscoverInfoCache.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/ScopeDiscoverInfoCache.java)
- [src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredAnonBreakTarget.java](src/org/benf/cfr/reader/bytecode/analysis/structured/statement/UnstructuredAnonBreakTarget.java)
- [src/org/benf/cfr/reader/bytecode/analysis/variables/VariableNamer.java](src/org/benf/cfr/reader/bytecode/analysis/variables/VariableNamer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/variables/VariableNamerDefault.java](src/org/benf/cfr/reader/bytecode/analysis/variables/VariableNamerDefault.java)
- [src/org/benf/cfr/reader/bytecode/analysis/variables/VariableNamerHinted.java](src/org/benf/cfr/reader/bytecode/analysis/variables/VariableNamerHinted.java)
- [src/org/benf/cfr/reader/entities/attributes/LocalVariableEntry.java](src/org/benf/cfr/reader/entities/attributes/LocalVariableEntry.java)

</details>



## Purpose and Scope

Variable Scope Discovery is the system responsible for determining where local variables should be declared in decompiled Java source code. In Java bytecode, variables are represented as numbered slots in the local variable table, but in Java source code, each variable must be explicitly declared at the appropriate scope level with the correct type. This system analyzes the structured statement tree (Op04) to determine:

1. Which scope each variable belongs to (method level, block level, loop level, etc.)
2. Which specific statement should declare the variable (the "creator")
3. Whether variables can be inlined or must be explicitly declared

For information about the structured statement tree itself, see [Structured Statement Interface](). For block structure and nesting, see [Block and Nesting]().

## Overview

The variable scope discovery system operates after the code has been transformed into structured statements (Op04) but before final output generation. It performs a multi-pass analysis using implementations of `LValueScopeDiscoverer`.

**Pass 1 - Scope Tracing**: Walk through all structured statements, calling `traceLocalVariableScope` on each, to collect information about where variables are read and written. The `AbstractLValueScopeDiscoverer` class maintains a scope stack and tracks variable usage.

**Pass 2 - Creator Marking**: After analyzing scope requirements, the system calls `markCreator` on specific statements to mark them as the declaration point for variables. These statements will output type declarations when dumped.

```mermaid
graph TB
    subgraph "Pass 1: Scope Tracing"
        Start["Op04 Structured Statements"]
        Discoverer["LValueScopeDiscoverer Implementation"]
        Trace["traceLocalVariableScope() on each statement"]
        Collect["Collect Variable Reads/Writes"]
        
        Start --> Discoverer
        Discoverer --> Trace
        Trace --> Collect
    end
    
    subgraph "Pass 2: Creator Marking"
        Analyze["Determine Declaration Scopes"]
        Mark["markCreator() on statements"]
        Output["Statements marked as creators"]
        
        Collect --> Analyze
        Analyze --> Mark
        Mark --> Output
    end
    
    subgraph "Key Classes"
        ALVSD["AbstractLValueScopeDiscoverer"]
        LVSDI["LValueScopeDiscoverImpl"]
        LCSDI["LocalClassScopeDiscoverImpl"]
    end
    
    Discoverer -.-> ALVSD
    ALVSD -.-> LVSDI
    ALVSD -.-> LCSDI
```

**Sources**: [org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LValueScopeDiscoverer.java:14-36](), [org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/AbstractLValueScopeDiscoverer.java:34-114](), [org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LValueScopeDiscoverImpl.java:21-27]()

## Core Interface: LValueScopeDiscoverer

The `LValueScopeDiscoverer` interface defines the contract for identifying variable lifetimes and declaration points. It extends `LValueUsageCollector` and `LValueAssignmentCollector`.

| Method | Purpose |
|--------|---------|
| `enterBlock(StructuredStatement)` | Pushes a new scope level onto the discovery stack [org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LValueScopeDiscoverer.java:17]() |
| `leaveBlock(StructuredStatement)` | Pops the current scope level and removes variables that have fallen out of scope [org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LValueScopeDiscoverer.java:19]() |
| `processOp04Statement(Op04StructuredStatement)` | Dispatches to the underlying `StructuredStatement` for scope tracing [org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LValueScopeDiscoverer.java:15]() |
| `collectLocalVariableAssignment(...)` | Records an assignment to a local variable to determine if it's the "earliest definition" [org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LValueScopeDiscoverer.java:29]() |
| `mark(StatementContainer)` | Sets the current statement being processed as a potential declaration anchor [org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LValueScopeDiscoverer.java:21]() |

**Sources**: [org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LValueScopeDiscoverer.java:1-37]()

## Implementation: AbstractLValueScopeDiscoverer

`AbstractLValueScopeDiscoverer` provides the core logic for tracking the "earliest definition" of variables across nested blocks.

### Scope Management
The discoverer maintains `earliestDefinition` (a map of `NamedVariable` to `ScopeDefinition`) and `earliestDefinitionsByLevel`. When `enterBlock` is called, the `currentDepth` is incremented [org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/AbstractLValueScopeDiscoverer.java:75-82](). When `leaveBlock` is called, all variables defined at the current level are removed from the global `earliestDefinition` map, as they are no longer in scope [org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/AbstractLValueScopeDiscoverer.java:100-114]().

### Variable Discovery Logic
When a variable is encountered (either via read or write), the discoverer checks if it has been seen before:
1. If not seen, a new `ScopeDefinition` is created at the current depth [org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LValueScopeDiscoverImpl.java:49-53]().
2. If seen, but the type has changed (e.g., due to stack slot reuse), the discoverer may trigger a `mutatingRenameUnClash` to split the variable into two distinct source-level variables [org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LValueScopeDiscoverImpl.java:60-72]().

```mermaid
graph TD
    VarIn["Variable Encountered"]
    Known{"Already in<br/>earliestDefinition?"}
    TypeMatch{"Type Matches?"}
    NewScope["Create ScopeDefinition<br/>at currentDepth"]
    Unclash["mutatingRenameUnClash()<br/>Create new Variable"]
    Ignore["Already Scoped"]

    VarIn --> Known
    Known -->|No| NewScope
    Known -->|Yes| TypeMatch
    TypeMatch -->|Yes| Ignore
    TypeMatch -->|No| Unclash
    Unclash --> NewScope
```

**Sources**: [org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/AbstractLValueScopeDiscoverer.java:40-68](), [org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LValueScopeDiscoverImpl.java:30-73]()

## Variable Naming and Unclashing

Variable naming is handled by the `VariableNamer` hierarchy. During scope discovery, if the same stack slot is used for different types, or if naming hints from the `LocalVariableTable` overlap, the system must "unclash" them.

### VariableNamerHinted
This implementation uses `LocalVariableEntry` attributes from the class file to provide original names [org/benf/cfr/reader/bytecode/analysis/variables/VariableNamerHinted.java:15-37](). It uses a `TreeSet` to find the most appropriate name for a given bytecode offset [org/benf/cfr/reader/bytecode/analysis/variables/VariableNamerHinted.java:48-56]().

### Mutating Rename
The `mutatingRenameUnClash` method is critical when the same identifier is used in a way that would be illegal in Java source (e.g., different types in the same scope). It appends numeric suffixes until a unique name is found [org/benf/cfr/reader/bytecode/analysis/variables/VariableNamerHinted.java:99-127]().

**Sources**: [org/benf/cfr/reader/bytecode/analysis/variables/VariableNamerHinted.java:15-129](), [org/benf/cfr/reader/bytecode/analysis/variables/VariableNamerDefault.java:48-72]()

## Pattern Matching Scope (instanceof)

CFR supports modern Java `instanceof` pattern matching. The `LValueScopeDiscoverImpl` checks the `INSTANCEOF_PATTERN` option [org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LValueScopeDiscoverImpl.java:26](). 

If enabled, the `InstanceofMatchTidyingRewriter` identifies variables that are assigned the result of a cast immediately following an `instanceof` check. It can then "tidy" these into a single pattern match expression [org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/InstanceofMatchTidyingRewriter.java:34-52]().

1. **SearchPass**: Identifies `InstanceOfExpressionDefining` and associated `StructuredDefinition` statements [org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/InstanceofMatchTidyingRewriter.java:54-69]().
2. **AssignRemover**: Nops out the redundant assignment/definition and replaces the `instanceof` with a pattern match [org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/InstanceofMatchTidyingRewriter.java:124-132]().

**Sources**: [org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/InstanceofMatchTidyingRewriter.java:28-132](), [org/benf/cfr/reader/bytecode/analysis/parse/expression/InstanceOfExpressionDefining.java:24-34]()

## Local Class Scope Discovery

`LocalClassScopeDiscoverImpl` is a specialized discoverer used to determine the scope of local classes and anonymous inner classes [org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LocalClassScopeDiscoverImpl.java:27-34](). 

It uses a `TypeUsageSpotter` (an `AbstractTypeUsageCollector`) to find where local classes are referenced [org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LocalClassScopeDiscoverImpl.java:156-185](). If a local class is used, it defines a `SentinelLocalClassLValue` to ensure the class definition is placed in the correct scope block [org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LocalClassScopeDiscoverImpl.java:110-120]().

**Sources**: [org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/LocalClassScopeDiscoverImpl.java:27-188]()

## Summary of Data Flow

```mermaid
graph LR
    subgraph "Input Entities"
        LVE["LocalVariableEntry<br/>(Bytecode Attributes)"]
        CP["ConstantPool"]
    end

    subgraph "Discovery Logic"
        VNH["VariableNamerHinted"]
        ALVSD["AbstractLValueScopeDiscoverer"]
        SDC["ScopeDiscoverInfoCache"]
    end

    subgraph "Output State"
        ScopeDef["ScopeDefinition<br/>(Depth, Block, Statement)"]
        CreatorMark["markCreator() calls"]
    end

    LVE --> VNH
    CP --> VNH
    VNH --> ALVSD
    ALVSD --> SDC
    ALVSD --> ScopeDef
    ScopeDef --> CreatorMark
```

**Sources**: [org/benf/cfr/reader/bytecode/analysis/variables/VariableNamerHinted.java:32-37](), [org/benf/cfr/reader/bytecode/analysis/parse/utils/scope/AbstractLValueScopeDiscoverer.java:40-56](), [org/benf/cfr/reader/entities/attributes/LocalVariableEntry.java:3-16]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/Driver.java](src/org/benf/cfr/reader/Driver.java)
- [src/org/benf/cfr/reader/Main.java](src/org/benf/cfr/reader/Main.java)
- [src/org/benf/cfr/reader/PluginRunner.java](src/org/benf/cfr/reader/PluginRunner.java)
- [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java](src/org/benf/cfr/reader/bytecode/CodeAnalyser.java)
- [src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java](src/org/benf/cfr/reader/bytecode/CodeAnalyserWholeClass.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/BadCompareRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/BadCompareRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AnonymousClassConstructorRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/AnonymousClassConstructorRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/IllegalGenericRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/IllegalGenericRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/LValue.java](src/org/benf/cfr/reader/bytecode/analysis/parse/LValue.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/AbstractLValue.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/AbstractLValue.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/ArrayVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/ArrayVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StackSSALabel.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StackSSALabel.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java](src/org/benf/cfr/reader/bytecode/analysis/parse/utils/CreationCollector.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java](src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java](src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/BoundSuperCollector.java](src/org/benf/cfr/reader/bytecode/analysis/types/BoundSuperCollector.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java](src/org/benf/cfr/reader/bytecode/analysis/types/GenericTypeBinder.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaArrayTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericBaseInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericBaseInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericPlaceholderTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaGenericRefTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaIntersectionTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaIntersectionTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/JavaWildcardTypeInstance.java](src/org/benf/cfr/reader/bytecode/analysis/types/JavaWildcardTypeInstance.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java](src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java](src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java)
- [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java](src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java)
- [src/org/benf/cfr/reader/bytecode/analysis/variables/Ident.java](src/org/benf/cfr/reader/bytecode/analysis/variables/Ident.java)
- [src/org/benf/cfr/reader/bytecode/analysis/variables/VariableFactory.java](src/org/benf/cfr/reader/bytecode/analysis/variables/VariableFactory.java)
- [src/org/benf/cfr/reader/entities/ClassFile.java](src/org/benf/cfr/reader/entities/ClassFile.java)
- [src/org/benf/cfr/reader/entities/Method.java](src/org/benf/cfr/reader/entities/Method.java)
- [src/org/benf/cfr/reader/state/ClassFileRelocator.java](src/org/benf/cfr/reader/state/ClassFileRelocator.java)
- [src/org/benf/cfr/reader/state/ClassFileSourceImpl.java](src/org/benf/cfr/reader/state/ClassFileSourceImpl.java)
- [src/org/benf/cfr/reader/state/DCCommonState.java](src/org/benf/cfr/reader/state/DCCommonState.java)
- [src/org/benf/cfr/reader/util/DecompilerComment.java](src/org/benf/cfr/reader/util/DecompilerComment.java)
- [src/org/benf/cfr/reader/util/DecompilerComments.java](src/org/benf/cfr/reader/util/DecompilerComments.java)
- [src/org/benf/cfr/reader/util/MiscConstants.java](src/org/benf/cfr/reader/util/MiscConstants.java)
- [src/org/benf/cfr/reader/util/getopt/GetOptSinkFactory.java](src/org/benf/cfr/reader/util/getopt/GetOptSinkFactory.java)
- [src/org/benf/cfr/reader/util/getopt/MutableOptions.java](src/org/benf/cfr/reader/util/getopt/MutableOptions.java)
- [src/org/benf/cfr/reader/util/getopt/Options.java](src/org/benf/cfr/reader/util/getopt/Options.java)
- [src/org/benf/cfr/reader/util/getopt/OptionsImpl.java](src/org/benf/cfr/reader/util/getopt/OptionsImpl.java)
- [src/org/benf/cfr/reader/util/output/DumperFactory.java](src/org/benf/cfr/reader/util/output/DumperFactory.java)

</details>



This glossary defines codebase-specific terms, jargon, and domain concepts used throughout the CFR decompiler. It serves as a technical reference for onboarding engineers to understand the internal abstractions and data flow.

## OpGraph Stages

CFR processes bytecode through a series of "Operation Graphs" (OpGraphs), each representing a different level of abstraction and analysis.

| Stage | Class | Purpose |
| :--- | :--- | :--- |
| **Op01** | `Op01WithProcessedDataAndByteJumps` | Raw bytecode instructions and their immediate byte offsets. [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:6]() |
| **Op02** | `Op02WithProcessedDataAndRefs` | Stack-aware representation. Handles stack simulation, stack depth calculation, and basic exception block identification. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:58]() |
| **Op03** | `Op03SimpleStatement` | SSA-form graph where stack slots have been replaced by variables. This is the primary stage for control flow analysis (loops, conditionals). [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:51]() |
| **Op04** | `Op04StructuredStatement` | High-level structured representation (e.g., `if`, `while`, `try-catch`). This stage is used for final code generation. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op04StructuredStatement.java:47]() |

### Pipeline Data Flow

The following diagram illustrates how raw bytecode is transformed through these stages within the `CodeAnalyser`.

**Diagram: Pipeline Transformation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Bytecode["Bytecode Stream"]
        StackAnalysis["Stack Simulation"]
        ControlFlow["Control Flow Recovery"]
        StructuredCode["Structured AST"]
    end

    subgraph "Code Entity Space"
        ByteData["ByteData"]
        Op01["Op01WithProcessedDataAndByteJumps"]
        Op02["Op02WithProcessedDataAndRefs"]
        Op03["Op03SimpleStatement"]
        Op04["Op04StructuredStatement"]
        
        ByteData -- "parsed by" --> Op01
        Op01 -- "stack simulated in" --> Op02
        Op02 -- "SSA transformed to" --> Op03
        Op03 -- "structured into" --> Op04
    end

    Bytecode -.-> ByteData
    StackAnalysis -.-> Op02
    ControlFlow -.-> Op03
    StructuredCode -.-> Op04
```
Sources: [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:6-10](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:58-110](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:75-100]()

---

## SSA (Static Single Assignment)

CFR uses a variant of SSA form in the **Op03** stage to track variable versions and simplify data flow analysis.

*   **SSAIdent**: A unique identifier for a version of a variable. [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/SSAIdent.java]()
*   **SSAIdentifiers**: A container mapping `LValue` (like local variables) to their current `SSAIdent`. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:61]()
*   **Slot**: Represents a JVM local variable index. In Op02, these are tracked via `localVariablesBySlot`. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:85]()

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:61-79](), [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op02WithProcessedDataAndRefs.java:84-85]()

---

## Type System Concepts

CFR maintains a sophisticated type system to handle generics, primitives, and class hierarchies.

*   **JavaTypeInstance**: The base interface for all types in CFR. [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java]()
*   **InferredJavaType**: A wrapper that allows types to be refined during analysis. Multiple expressions may point to the same `InferredJavaType` instance, allowing type information to propagate (e.g., if a variable is passed to a method requiring `char`, the inferred type of that variable becomes `char`). [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:39-60]()
*   **BindingSuperContainer**: Stores information about superclasses and interfaces with their generic bindings. [src/org/benf/cfr/reader/bytecode/analysis/types/BindingSuperContainer.java]()
*   **RawJavaType**: Represents primitive types (INT, BOOLEAN, etc.) and the special `NULL` type. [src/org/benf/cfr/reader/bytecode/analysis/types/RawJavaType.java]()

### Type Hierarchy and Inference

**Diagram: Type System Abstractions**
```mermaid
graph BT
    subgraph "JavaTypeInstance Hierarchy"
        JavaRefTypeInstance["JavaRefTypeInstance (Classes)"]
        JavaArrayTypeInstance["JavaArrayTypeInstance"]
        JavaGenericRefTypeInstance["JavaGenericRefTypeInstance"]
        RawJavaType["RawJavaType (Primitives)"]
        
        JavaRefTypeInstance -- "implements" --> JTI["JavaTypeInstance"]
        JavaArrayTypeInstance -- "implements" --> JTI
        JavaGenericRefTypeInstance -- "extends" --> JavaRefTypeInstance
        RawJavaType -- "implements" --> JTI
    end

    subgraph "Inference Wrapper"
        IJT["InferredJavaType"]
        IJT -- "points to" --> JTI
    end
```
Sources: [src/org/benf/cfr/reader/bytecode/analysis/types/discovery/InferredJavaType.java:16-38](), [src/org/benf/cfr/reader/bytecode/analysis/types/JavaRefTypeInstance.java:25](), [src/org/benf/cfr/reader/bytecode/analysis/types/JavaTypeInstance.java:1]()

---

## Sugar and Resugaring

"Sugar" refers to high-level Java constructs that are compiled into simpler bytecode patterns. "Resugaring" is the process of recovering these high-level constructs.

*   **ConstructorInvokationSimple**: A standard `new X()` call. [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationSimple.java]()
*   **ConstructorInvokationAnonymousInner**: An anonymous class instantiation, which requires resugaring the `InnerClass` and its constructor. [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java]()
*   **Enum Resugaring**: Handled by `EnumClassRewriter` and `MethodPrototype.hide(int)` to remove synthetic arguments (like `name` and `ordinal`) from enum constructors. [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java:119-125]()

Sources: [src/org/benf/cfr/reader/bytecode/analysis/types/MethodPrototype.java:104-125](), [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/ConstructorInvokationAnonymousInner.java:1]()

---

## Block and Control Flow Identifiers

*   **BlockIdentifier**: A unique ID used to mark a range of instructions belonging to a specific structure (like a `try` block or a `loop`). [src/org/benf/cfr/reader/bytecode/analysis/parse/utils/BlockIdentifier.java]()
*   **InstrIndex**: A comparable index used to maintain the linear order of instructions even as the graph is manipulated. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:59]()
*   **containedInBlocks**: A set of `BlockIdentifier`s that a specific statement belongs to. [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:73]()

Sources: [src/org/benf/cfr/reader/bytecode/analysis/opgraph/Op03SimpleStatement.java:59-73]()

---

## Recovery System

CFR employs a progressive recovery system when standard decompilation fails. This is controlled by `RecoveryOptions`.

*   **RecoveryOptions**: A collection of `RecoveryOption` flags that are toggled when analysis fails. [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:99-115]()
*   **DecompilerComment**: Metadata added to the output to explain why certain code looks the way it does or to warn about failed analysis (e.g., `AGGRESSIVE_EXCEPTION_AGG`). [src/org/benf/cfr/reader/util/DecompilerComment.java]()
*   **TypeClash**: A situation where SSA analysis finds a variable used as two incompatible types, requiring the `RECOVER_TYPECLASHES` strategy. [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:100]()

Sources: [src/org/benf/cfr/reader/bytecode/CodeAnalyser.java:99-130](), [src/org/benf/cfr/reader/util/DecompilerComment.java:1]()

---

## JVM Abstractions

*   **ClassFile**: The internal representation of a `.class` file, containing the constant pool, fields, and methods. [src/org/benf/cfr/reader/entities/ClassFile.java:91]()
*   **ConstantPool**: The JVM constant pool, accessed frequently to resolve names, types, and literals. [src/org/benf/cfr/reader/entities/constantpool/ConstantPool.java]()
*   **AttributeCode**: The attribute containing the actual bytecode of a method. [src/org/benf/cfr/reader/entities/attributes/AttributeCode.java]()
*   **JVMInstr**: An enum representing individual JVM opcodes (e.g., `aload_0`, `invokevirtual`). [src/org/benf/cfr/reader/bytecode/opcode/JVMInstr.java]()

Sources: [src/org/benf/cfr/reader/entities/ClassFile.java:91-118](), [src/org/benf/cfr/reader/entities/Method.java:94-105]()