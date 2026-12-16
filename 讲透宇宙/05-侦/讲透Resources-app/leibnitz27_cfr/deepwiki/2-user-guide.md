<!-- source: DeepWiki mcp.deepwiki.com · repo leibnitz27/cfr · page 2 User Guide · fetched 2026-11-16 -->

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

