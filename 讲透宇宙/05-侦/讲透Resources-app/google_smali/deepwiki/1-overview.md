<!-- source: DeepWiki mcp.deepwiki.com · repo google/smali · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS](AUTHORS)
- [README.md](README.md)
- [baksmali/build.gradle](baksmali/build.gradle)
- [build.gradle](build.gradle)
- [dexlib2/accessorTestGenerator/build.gradle](dexlib2/accessorTestGenerator/build.gradle)
- [dexlib2/build.gradle](dexlib2/build.gradle)
- [gradle/wrapper/gradle-wrapper.jar](gradle/wrapper/gradle-wrapper.jar)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [gradlew](gradlew)
- [gradlew.bat](gradlew.bat)
- [smali/build.gradle](smali/build.gradle)
- [util/build.gradle](util/build.gradle)

</details>



This document provides an overview of the smali repository, a comprehensive toolkit for Android Dalvik bytecode manipulation. The smali project consists of an assembler (`smali`) that converts human-readable assembly code to DEX bytecode, a disassembler (`baksmali`) that performs the reverse operation, and supporting libraries for programmatic DEX file manipulation.

For detailed information about individual tools and components, see:
- [smali Assembler](#2.1) - Converting Smali assembly to DEX bytecode
- [baksmali Disassembler](#2.2) - Converting DEX bytecode to Smali assembly  
- [dexlib2 Library](#2.3) - Core programmatic DEX manipulation
- [Smali Language Processing](#3) - Lexical analysis, parsing, and grammar

## Project Purpose and Scope

The smali toolkit serves as a complete solution for Android bytecode analysis and manipulation. It supports the full functionality of the DEX format including annotations, debug information, line information, and all Dalvik instruction formats. The project originated as a fork of the original smali project by JesusFreke, with namespace changes from `org.jf` to `com.android.tools.smali` and ongoing maintenance by Google.

**High-Level Architecture**
```mermaid
graph TD
    subgraph "Command Line Tools"
        SMALI_TOOL["smali"]
        BAKSMALI_TOOL["baksmali"]
    end
    
    subgraph "Core Libraries"
        DEXLIB2["dexlib2"]
        UTIL["util"]
    end
    
    subgraph "Language Processing"
        LEXER["JFlex Lexer"]
        PARSER["ANTLR Parser"]
        WALKER["ANTLR TreeWalker"]
    end
    
    subgraph "File Formats"
        SMALI_FILES[".smali files"]
        DEX_FILES[".dex files"]
        OAT_FILES[".oat/.vdex files"]
    end
    
    SMALI_FILES -->|"assemble"| SMALI_TOOL
    SMALI_TOOL --> DEX_FILES
    DEX_FILES -->|"disassemble"| BAKSMALI_TOOL
    BAKSMALI_TOOL --> SMALI_FILES
    
    SMALI_TOOL --> DEXLIB2
    BAKSMALI_TOOL --> DEXLIB2
    SMALI_TOOL --> UTIL
    BAKSMALI_TOOL --> UTIL
    
    SMALI_TOOL --> LEXER
    SMALI_TOOL --> PARSER
    SMALI_TOOL --> WALKER
    
    DEXLIB2 --> OAT_FILES
```

Sources: [README.md:1-23](), [build.gradle:70-71]()

## Core Module Architecture

The smali toolkit is organized into four primary modules, each serving a distinct role in the bytecode manipulation pipeline:

| Module | Purpose | Main Classes | Maven Artifact |
|--------|---------|--------------|-----------------|
| `smali` | Assembler tool | `com.android.tools.smali.smali.Main` | `com.android.tools.smali:smali` |
| `baksmali` | Disassembler tool | `com.android.tools.smali.baksmali.Main` | `com.android.tools.smali:smali-baksmali` |
| `dexlib2` | Core DEX library | `DexBackedDexFile`, `DexBuilder` | `com.android.tools.smali:smali-dexlib2` |
| `util` | Shared utilities | Various utility classes | `com.android.tools.smali:smali-util` |

**Module Dependencies**
```mermaid
graph TD
    SMALI_MOD["smali module"]
    BAKSMALI_MOD["baksmali module"]
    DEXLIB2_MOD["dexlib2 module"]
    UTIL_MOD["util module"]
    
    SMALI_MOD --> DEXLIB2_MOD
    SMALI_MOD --> UTIL_MOD
    BAKSMALI_MOD --> DEXLIB2_MOD
    BAKSMALI_MOD --> UTIL_MOD
    UTIL_MOD --> DEXLIB2_MOD
    
    subgraph "External Dependencies"
        ANTLR["ANTLR Runtime"]
        GUAVA["Guava"]
        JCOMMANDER["JCommander"]
    end
    
    SMALI_MOD --> ANTLR
    SMALI_MOD --> GUAVA
    SMALI_MOD --> JCOMMANDER
    BAKSMALI_MOD --> GUAVA
    BAKSMALI_MOD --> JCOMMANDER
```

Sources: [build.gradle:70-71](), [smali/build.gradle:82-93](), [baksmali/build.gradle:48-57](), [dexlib2/build.gradle:97-107](), [util/build.gradle:39-45]()

## Build System and Artifacts

The project uses a multi-module Gradle build system with version `3.0.9` and supports Java 8 compatibility. The build produces both standard JAR artifacts and self-contained "fat" JARs for command-line usage.

**Build Artifacts**
- `smali-x.y.z-fat.jar` - Self-contained assembler executable
- `baksmali-x.y.z-fat.jar` - Self-contained disassembler executable  
- Maven artifacts published to Google Maven repository

**Build Configuration**
```mermaid
graph TD
    ROOT_GRADLE["build.gradle"]
    
    subgraph "Module Builds"
        SMALI_BUILD["smali/build.gradle"]
        BAKSMALI_BUILD["baksmali/build.gradle"]
        DEXLIB2_BUILD["dexlib2/build.gradle"]
        UTIL_BUILD["util/build.gradle"]
    end
    
    subgraph "Code Generation"
        ANTLR_GEN["ANTLR Grammar Generation"]
        JFLEX_GEN["JFlex Lexer Generation"]
        ACCESSOR_GEN["Accessor Test Generation"]
    end
    
    ROOT_GRADLE --> SMALI_BUILD
    ROOT_GRADLE --> BAKSMALI_BUILD
    ROOT_GRADLE --> DEXLIB2_BUILD
    ROOT_GRADLE --> UTIL_BUILD
    
    SMALI_BUILD --> ANTLR_GEN
    SMALI_BUILD --> JFLEX_GEN
    DEXLIB2_BUILD --> ACCESSOR_GEN
```

Sources: [build.gradle:33-34](), [build.gradle:87-90](), [smali/build.gradle:31-32](), [dexlib2/build.gradle:118-125]()

## Processing Pipeline

The smali toolkit follows a bidirectional processing pipeline that converts between human-readable Smali assembly and binary DEX bytecode:

**Assembly Process (smali → DEX)**
1. **Lexical Analysis** - `smaliLexer.jflex` tokenizes Smali source code
2. **Parsing** - `smaliParser.g` builds abstract syntax tree
3. **Semantic Analysis** - `smaliTreeWalker.g` performs type checking and validation
4. **DEX Generation** - `dexlib2.DexBuilder` creates binary DEX output

**Disassembly Process (DEX → smali)**
1. **DEX Loading** - `DexBackedDexFile` reads binary DEX format
2. **Analysis** - Method analysis with register type inference
3. **Formatting** - Adaptors generate human-readable Smali output

This processing pipeline supports the complete Dalvik instruction set (~240 instructions) and handles advanced features like annotations, debug information, and exception handling.

Sources: [smali/build.gradle:125-131](), [baksmali/build.gradle:40-46](), [README.md:19-22]()

---

