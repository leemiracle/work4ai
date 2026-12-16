<!-- source: DeepWiki mcp.deepwiki.com · repo JesusFreke/smali · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [baksmali/build.gradle](baksmali/build.gradle)
- [baksmali/src/main/java/org/jf/baksmali/Adaptors/MethodDefinition.java](baksmali/src/main/java/org/jf/baksmali/Adaptors/MethodDefinition.java)
- [build.gradle](build.gradle)
- [dexlib2/accessorTestGenerator/build.gradle](dexlib2/accessorTestGenerator/build.gradle)
- [dexlib2/build.gradle](dexlib2/build.gradle)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [smali/build.gradle](smali/build.gradle)
- [smali/src/test/antlr/org/jf/smali/expectedTokensTestGrammar.g](smali/src/test/antlr/org/jf/smali/expectedTokensTestGrammar.g)
- [util/build.gradle](util/build.gradle)
- [util/src/test/java/org/jf/util/PathUtilTest.java](util/src/test/java/org/jf/util/PathUtilTest.java)

</details>



Smali/Baksmali is a toolset for working with Android's Dalvik Executable (DEX) format. This toolset provides the ability to disassemble, modify, and reassemble Android applications or libraries, making it an essential resource for Android application analysis, modification, and development.

This page introduces the core components of the Smali/Baksmali project, their interactions, and the typical workflows for working with DEX files. For detailed information about using the command-line tools, see [Command-line Usage](#5).

## What is Smali/Baksmali?

Smali (from the Icelandic word for "assembler") and Baksmali (meaning "disassembler") are tools for working with DEX files:

- **Smali** is an assembler that converts human-readable Smali syntax into DEX bytecode.
- **Baksmali** is a disassembler that converts DEX bytecode into human-readable Smali syntax.
- **dexlib2** is the underlying library that provides APIs for reading, writing, and manipulating DEX files.

These tools serve a similar purpose to tools like `javap` and `javac` but for Android's DEX format instead of Java's class files.

Sources: [build.gradle:32-75](), [smali/build.gradle:32-136](), [baksmali/build.gradle:31-128]()

## System Architecture

The overall architecture of the Smali/Baksmali system consists of several key components that work together to provide functionality for working with DEX files.

### Core Components Diagram

```mermaid
graph TD
    subgraph "Core Libraries"
        dexlib2["dexlib2 (DEX Reading/Writing)"]
        util["util (Shared Utilities)"]
    end

    subgraph "Command Line Tools"
        smali["smali (Assembler)"]
        baksmali["baksmali (Disassembler)"]
    end

    dexlib2 -- "used by" --> smali
    dexlib2 -- "used by" --> baksmali
    util -- "used by" --> smali
    util -- "used by" --> baksmali
    util -- "used by" --> dexlib2
```

Sources: [build.gradle:71-73](), [smali/build.gradle:76-81](), [baksmali/build.gradle:41-49](), [util/build.gradle:32-38]()

### Component Responsibilities

- **dexlib2**: Core library for working with DEX files, provides APIs for reading, analyzing, and writing DEX files.
- **smali**: Command-line tool and library for assembling Smali syntax into DEX files.
- **baksmali**: Command-line tool and library for disassembling DEX files into Smali syntax.
- **util**: Utility classes shared across other components.

Sources: [build.gradle:71-73](), [dexlib2/build.gradle:1-109]()

## Data Flow and Processing

Smali/Baksmali operates on various Android-related file formats, with DEX files being the central format. The system can process APK, ODEX, and OAT files by extracting their DEX components.

### File Processing Workflow

```mermaid
flowchart LR
    subgraph "Input Files"
        dexFile["DEX File"]
        apkFile["APK File"]
        odexFile["ODEX File"]
        oatFile["OAT File"]
    end
    
    subgraph "Processing"
        dexFileFactory["DexFileFactory"]
        multiDexContainer["MultiDexContainer"]
    end
    
    subgraph "Disassembly (baksmali)"
        classDefinition["ClassDefinition"]
        methodDefinition["MethodDefinition"]
        smaliOutput["Smali Files (.smali)"]
    end
    
    subgraph "Assembly (smali)"
        smaliInput["Smali Files (.smali)"]
        smaliLexer["smaliLexer"]
        smaliParser["smaliParser"]
        smaliTreeWalker["smaliTreeWalker"]
        dexBuilder["DexBuilder"]
        dexPool["DexPool"]
        outputDexFile["Output DEX File"]
    end
    
    dexFile --> dexFileFactory
    apkFile --> dexFileFactory
    odexFile --> dexFileFactory
    oatFile --> dexFileFactory
    
    dexFileFactory --> multiDexContainer
    multiDexContainer --> classDefinition
    
    classDefinition --> methodDefinition
    methodDefinition --> smaliOutput
    
    smaliInput --> smaliLexer
    smaliLexer --> smaliParser
    smaliParser --> smaliTreeWalker
    smaliTreeWalker --> dexBuilder
    dexBuilder --> dexPool
    dexPool --> outputDexFile
```

Sources: [baksmali/src/main/java/org/jf/baksmali/Adaptors/MethodDefinition.java:28-620](), [smali/build.gradle:32-136]()

## DEX File Handling

The Smali/Baksmali system handles DEX files through a well-structured API that allows for reading, analyzing, and writing DEX content.

### DEX Processing Components

```mermaid
classDiagram
    class DexFileFactory {
        +loadDexFile()
        +loadDexContainer()
    }
    
    class MultiDexContainer {
        <<interface>>
        +getDexEntryNames()
        +getEntry()
    }
    
    class DexBackedDexFile {
        +getClasses()
        +getClassDefs()
    }
    
    class DexBackedClassDef {
        +getMethods()
        +getFields()
    }
    
    class MethodImplementation {
        +getRegisterCount()
        +getInstructions()
        +getTryBlocks()
    }
    
    class DexPool {
        +internClass()
        +internField()
        +internMethod()
    }
    
    class BuilderDexPool {
        +writeTo()
    }
    
    DexFileFactory --> MultiDexContainer
    DexFileFactory --> DexBackedDexFile
    DexBackedDexFile --> DexBackedClassDef
    DexBackedClassDef --> MethodImplementation
    DexPool --|> BuilderDexPool
```

Sources: [dexlib2/build.gradle:1-109]()

## Disassembly Process (baksmali)

The disassembly process involves converting DEX bytecode into human-readable Smali syntax files. This process is handled by the baksmali tool.

### Disassembly Workflow

1. Load the DEX file using `DexFileFactory`
2. Process each class definition
3. For each method in the class:
   - Analyze method instructions
   - Format instructions as Smali syntax
   - Output formatted Smali code

The key classes involved in this process include:

- `DisassembleCommand`: Manages the disassembly process
- `ClassDefinition`: Represents a class being disassembled
- `MethodDefinition`: Handles the disassembly of a method
- `MethodAnalyzer`: Analyzes method instructions and their relationships

Sources: [baksmali/src/main/java/org/jf/baksmali/Adaptors/MethodDefinition.java:28-620](), [baksmali/build.gradle:31-128]()

## Assembly Process (smali)

The assembly process converts Smali syntax files into DEX bytecode. This is handled by the smali tool.

### Assembly Workflow

1. Parse Smali syntax files using the lexer and parser
2. Build DEX representation using `DexBuilder`
3. Write the DEX file using `DexPool`

The key components involved include:

- `smaliLexer`: Tokenizes Smali input files
- `smaliParser`: Parses tokens into a syntax tree
- `smaliTreeWalker`: Processes the syntax tree
- `DexBuilder`: Builds DEX structures from parsed Smali code
- `DexPool`: Manages DEX references and writes the final DEX file

Sources: [smali/build.gradle:32-136]()

## Build System and Project Structure

The Smali/Baksmali project uses Gradle for building and managing dependencies. The project is divided into several modules:

| Module | Description |
|--------|-------------|
| dexlib2 | Core library for DEX file processing |
| smali | Assembler for converting Smali syntax to DEX bytecode |
| baksmali | Disassembler for converting DEX bytecode to Smali syntax |
| util | Shared utilities |

Each module can be built separately, and there are also "fat" JAR files that include all dependencies for easier distribution and use.

Sources: [build.gradle:32-75](), [smali/build.gradle:91-107](), [baksmali/build.gradle:55-72]()

## Version and Distribution

As of the current documentation, the Smali/Baksmali project is at version 2.5.2. The project is released under the BSD 3-Clause License.

The tools can be used directly from the command line after building or using the pre-built releases. For command-line usage details, see [Disassembling with baksmali](#5.1) and [Assembling with smali](#5.2).

Sources: [build.gradle:32-75]()

---

