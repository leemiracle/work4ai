<!-- source: DeepWiki mcp.deepwiki.com · repo ohos-decompiler/abc-decompiler · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java](jadx-cli/src/main/java/jadx/cli/JCommanderWrapper.java)
- [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java](jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java)
- [jadx-cli/src/test/java/jadx/cli/JadxCLIArgsTest.java](jadx-cli/src/test/java/jadx/cli/JadxCLIArgsTest.java)
- [jadx-core/src/main/java/jadx/api/JadxArgs.java](jadx-core/src/main/java/jadx/api/JadxArgs.java)
- [jadx-core/src/main/java/jadx/api/plugins/utils/ZipSecurity.java](jadx-core/src/main/java/jadx/api/plugins/utils/ZipSecurity.java)

</details>



ABC Decompiler is a tool for decompiling HarmonyOS bytecode (ABC) files into readable Java source code. It is built on top of the Jadx decompiler framework, extending it to support Ark Bytecode files. This project aims to provide a comprehensive solution for reverse engineering HarmonyOS applications by converting compiled bytecode back to human-readable source code.

For detailed information on building and running the tool, see [Getting Started](#1.2).

## What is ABC Decompiler?

ABC Decompiler combines the capabilities of the Jadx decompiler with specialized handling for HarmonyOS's Ark Bytecode format. The tool allows researchers, developers, and security professionals to analyze HarmonyOS applications by extracting Java source code from compiled bytecode files.

Currently, the project has implemented 227 out of 282 bytecode instructions, providing substantial coverage of the HarmonyOS bytecode specification. It supports both a command-line interface for batch processing and a graphical user interface for interactive analysis.

Sources: [README.md:3-22]()

## System Architecture

ABC Decompiler extends the Jadx decompiler framework to handle HarmonyOS bytecode files. The system maintains Jadx's overall architecture while implementing specialized components for ABC file parsing and processing.

### High-Level System Components

```mermaid
graph TD
    subgraph "ABC Decompiler"
        ABCInput["ABC File Input"]
        JadxCore["JadxDecompiler Core"]
        InsnProcessor["Instruction Processor"]
        CodeGen["Code Generator"]
        GUI["Graphical User Interface"]
    end
    
    ABCInput --> JadxCore
    JadxCore --> InsnProcessor
    InsnProcessor --> CodeGen
    CodeGen --> JavaCode["Java Source Code"]
    GUI --> JadxCore
```

The system consists of several key components:

- **Input Handling**: Accepts HarmonyOS bytecode files (.abc) and prepares them for decompilation
- **Core Decompiler**: Processes bytecode structures and converts them to an intermediate representation
- **Instruction Processing**: Handles specific ABC instruction formats and converts them to Java-equivalent operations
- **Code Generation**: Produces readable Java source code from the processed instructions
- **GUI**: Provides an interactive interface for loading, decompiling, and exploring code

Sources: [README.md:3-12](), [README.md:32-36]()

## Decompilation Pipeline

The decompilation process flows through several stages, transforming bytecode into human-readable source code:

```mermaid
flowchart LR
    subgraph "Input"
        ABC["HarmonyOS .abc Files"]
    end
    
    subgraph "Processing"
        Parse["Parse Bytecode"]
        InsnDecode["Decode Instructions"]
        Analyze["Analyze Control Flow"]
        Transform["Transform to IR"]
    end
    
    subgraph "Output"
        Generate["Generate Java Code"]
        JavaFiles["Java Source Files"]
    end
    
    ABC --> Parse
    Parse --> InsnDecode
    InsnDecode --> Analyze
    Analyze --> Transform
    Transform --> Generate
    Generate --> JavaFiles
```

1. **Input Stage**: The system accepts HarmonyOS `.abc` files, which contain the compiled bytecode
2. **Parsing Stage**: The bytecode structure is parsed to identify classes, methods, and fields
3. **Instruction Decoding**: The system decodes ABC instructions into an internal representation
4. **Analysis Stage**: Control flow analysis is performed to understand the logic structure
5. **Transformation**: Instructions are transformed into higher-level code constructs
6. **Code Generation**: Finally, the system generates readable Java source code

Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:50-54](), [jadx-core/src/main/java/jadx/api/JadxArgs.java:84-86]()

## Command-Line Interface vs GUI

ABC Decompiler provides two interfaces for users:

### Command-Line Interface (CLI)

The CLI mode allows for batch processing and automation. Users can specify various options to control the decompilation process:

```
jadx [options] <input files>
```

Common options include:
- `-d, --output-dir` - Specify output directory
- `-r, --no-res` - Skip resource processing
- `-s, --no-src` - Skip source code decompilation
- `--decompilation-mode` - Control code output mode (restructure, simple, fallback)

Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:37-63]()

### Graphical User Interface (GUI)

The GUI provides an interactive environment for exploring decompiled code, with features such as:
- Drag-and-drop file loading
- Navigable class hierarchy
- Syntax highlighting
- Search functionality

```mermaid
classDiagram
    class MainWindow {
        +JadxWrapper wrapper
        +open()
        +saveAll()
    }
    
    class JadxWrapper {
        +JadxDecompiler decompiler
        +load(File)
        +decompile()
    }
    
    class CodeArea {
        +load()
        +highlight()
    }
    
    MainWindow --> JadxWrapper: uses
    MainWindow --> CodeArea: contains
```

Sources: [README.md:9-13]()

## Core Processing Components

The decompilation engine consists of several key components working in sequence:

### Command Arguments Processing

The system first processes command-line arguments to configure the decompilation process:

```mermaid
graph TD
    JadxCLIArgs["JadxCLIArgs"] --> JadxArgs["JadxArgs"]
    JadxArgs --> JadxDecompiler["JadxDecompiler"]
```

JadxCLIArgs parses command-line options and converts them to JadxArgs, which are then used to configure the JadxDecompiler instance.

Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:301-352]()

### Instruction Processing

The instruction processing pipeline handles bytecode instructions:

```mermaid
graph TD
    InsnDecoder["InsnDecoder"] --> InsnNode["InsnNode"]
    InsnNode --> TypeInference["Type Inference"]
    InsnNode --> RegionMaker["Region Maker"]
    RegionMaker --> CodeGen["Code Generation"]
```

Sources: [README.md:33]()

## Current Status and Ongoing Development

ABC Decompiler is currently under active development with the following progress:

- ✅ Modified input handling to support ABC files
- ✅ Implemented 227 out of 282 instruction types
- ⬜ Optimization of bytecode representation and IR
- ⬜ Development of ABC-specific optimization modules
- ⬜ Implementation of data flow analysis for automated vulnerability detection

Sources: [README.md:17-28]()

## Requirements and Build Process

To build ABC Decompiler, you need:

- JDK 17 or higher
- A patched version of the abcde library installed to the local Maven repository

The build process involves:
1. Building and installing the patched abcde library
2. Updating Gradle dependencies to reference the correct version
3. Building the ABC Decompiler using Gradle

```
./gradlew dist
```

Sources: [README.md:40-69](), [gradle/wrapper/gradle-wrapper.properties:1-8]()

## Security Considerations

ABC Decompiler includes security protections when processing potentially malicious input files:

- Path traversal attack prevention
- Zip bomb detection
- Resource size validation
- Entry count limits

These security measures can be bypassed for trusted files by setting environment variables.

Sources: [jadx-core/src/main/java/jadx/api/plugins/utils/ZipSecurity.java:15-107]()

## Key Configuration Options

ABC Decompiler offers numerous configuration options to control the decompilation process:

| Category | Options |
|----------|---------|
| Output | Output directory, format (Java/JSON), source/resource inclusion |
| Decompilation | Decompilation mode, debug info, imports, inline methods |
| Optimization | Constant replacement, type inference, code restructuring |
| UI | Syntax highlighting, navigation, search capabilities |

Sources: [jadx-cli/src/main/java/jadx/cli/JadxCLIArgs.java:40-250](), [jadx-core/src/main/java/jadx/api/JadxArgs.java:134-164]()

## Related Systems

ABC Decompiler builds upon and integrates with several other systems:

1. **Jadx**: The base decompiler framework that ABC Decompiler extends
2. **abcde**: HarmonyOS bytecode tools that provide low-level functionality
3. **HarmonyOS**: The operating system whose bytecode format is being targeted

For more detailed information on the core decompilation process, see [Core Decompilation Engine](#2).

---

