<!-- source: DeepWiki mcp.deepwiki.com · repo google/smali · page 2 Core Tools and Libraries · fetched 2026-11-16 -->

# Core Tools and Libraries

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



This document provides an overview of the four main components that comprise the smali toolkit: the `smali` assembler, `baksmali` disassembler, `dexlib2` core library, and `util` shared utilities. It covers their architectural relationships, build configuration, and artifact generation.

For detailed information about the parsing pipeline and language processing, see [Smali Language Processing](#3). For specific implementation details of each component, see the individual component pages: [smali Assembler](#2.1), [baksmali Disassembler](#2.2), [dexlib2 Library](#2.3), and [Utility Components](#2.4).

## Architecture Overview

The smali toolkit follows a layered architecture where higher-level tools depend on lower-level libraries. The `dexlib2` library serves as the foundation for all DEX file operations, while `util` provides shared functionality across components.

```mermaid
graph TB
    subgraph "Command Line Tools"
        SMALI_TOOL["smali<br/>com.android.tools.smali.smali.Main"]
        BAKSMALI_TOOL["baksmali<br/>com.android.tools.smali.baksmali.Main"]
    end
    
    subgraph "Core Libraries" 
        DEXLIB2["dexlib2<br/>DEX File Manipulation"]
        UTIL["util<br/>Shared Utilities"]
    end
    
    subgraph "External Dependencies"
        ANTLR["ANTLR Runtime<br/>Parser Generation"]
        JFLEX["JFlex<br/>Lexer Generation"] 
        GUAVA["Guava<br/>Collections"]
        JCOMMANDER["JCommander<br/>CLI Parsing"]
        STRINGTEMPLATE["StringTemplate<br/>Code Generation"]
    end
    
    subgraph "Build Artifacts"
        SMALI_JAR["smali-x.y.z-fat.jar<br/>Self-contained Executable"]
        BAKSMALI_JAR["baksmali-x.y.z-fat.jar<br/>Self-contained Executable"]
        MAVEN_LIBS["Maven Artifacts<br/>com.android.tools.smali:*"]
    end
    
    SMALI_TOOL --> DEXLIB2
    SMALI_TOOL --> UTIL
    BAKSMALI_TOOL --> DEXLIB2
    BAKSMALI_TOOL --> UTIL
    UTIL --> DEXLIB2
    
    SMALI_TOOL --> ANTLR
    SMALI_TOOL --> JFLEX
    SMALI_TOOL --> JCOMMANDER
    BAKSMALI_TOOL --> JCOMMANDER
    BAKSMALI_TOOL --> STRINGTEMPLATE
    DEXLIB2 --> GUAVA
    
    SMALI_TOOL --> SMALI_JAR
    BAKSMALI_TOOL --> BAKSMALI_JAR
    SMALI_TOOL --> MAVEN_LIBS
    BAKSMALI_TOOL --> MAVEN_LIBS
    DEXLIB2 --> MAVEN_LIBS
    UTIL --> MAVEN_LIBS
```

Sources: [build.gradle:71](), [smali/build.gradle:82-93](), [baksmali/build.gradle:48-57](), [dexlib2/build.gradle:97-107](), [util/build.gradle:39-45]()

## Component Dependencies and Build Configuration

The project uses a multi-module Gradle build where dependencies are expressed through the `project()` function. The `maven_release_projects` configuration determines which components are published to Maven repositories.

```mermaid
graph LR
    subgraph "Module Dependencies"
        SMALI_MOD["smali module"]
        BAKSMALI_MOD["baksmali module"] 
        DEXLIB2_MOD["dexlib2 module"]
        UTIL_MOD["util module"]
        ACCESSOR_TEST["accessorTestGenerator module"]
    end
    
    subgraph "Build Tasks"
        FAT_JAR["fatJar task"]
        PROGUARD["proguard task"]
        PUBLISH["publish task"]
        GRAMMAR_GEN["generateGrammarSource task"]
        JFLEX_TASK["jflex task"]
    end
    
    subgraph "Generated Code"
        ANTLR_OUT["build/generated-src/antlr/main"]
        JFLEX_OUT["build/generated-src/jflex"]
        ACCESSOR_OUT["build/generated-src/accessorTest"]
    end
    
    SMALI_MOD -->|"project(':dexlib2')"| DEXLIB2_MOD
    SMALI_MOD -->|"project(':util')"| UTIL_MOD
    BAKSMALI_MOD -->|"project(':dexlib2')"| DEXLIB2_MOD  
    BAKSMALI_MOD -->|"project(':util')"| UTIL_MOD
    UTIL_MOD -->|"project(':dexlib2')"| DEXLIB2_MOD
    DEXLIB2_MOD -->|"project('accessorTestGenerator')"| ACCESSOR_TEST
    
    SMALI_MOD --> FAT_JAR
    BAKSMALI_MOD --> FAT_JAR
    FAT_JAR --> PROGUARD
    
    SMALI_MOD --> GRAMMAR_GEN
    SMALI_MOD --> JFLEX_TASK
    DEXLIB2_MOD --> ACCESSOR_TEST
    
    GRAMMAR_GEN --> ANTLR_OUT
    JFLEX_TASK --> JFLEX_OUT
    ACCESSOR_TEST --> ACCESSOR_OUT
```

Sources: [build.gradle:71](), [smali/build.gradle:83-84](), [baksmali/build.gradle:49-50](), [util/build.gradle:40](), [dexlib2/build.gradle:104]()

## Build System Configuration

The root build configuration establishes common settings and manages version information across all modules. Key aspects include:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Version | `3.0.9` | Base version for all modules |
| Java Compatibility | `VERSION_1_8` | Source and target compatibility |
| JCommander Version | Dynamic | `1.48` for development, `1.64` for release |
| Maven Group | `com.android.tools.smali` | Published artifact group ID |

The version management system automatically appends git commit information for development builds:

```mermaid
flowchart TD
    START["Build Process Start"] --> RELEASE_CHECK{"'release' in gradle tasks?"}
    
    RELEASE_CHECK -->|No| DEV_VERSION["Development Build"]
    RELEASE_CHECK -->|Yes| PROD_VERSION["Release Build"]
    
    DEV_VERSION --> GIT_CHECK["Get Git Commit Hash"]
    GIT_CHECK --> DIRTY_CHECK{"Working Directory Clean?"}
    DIRTY_CHECK -->|Yes| VERSION_SUFFIX["version-{8char-hash}"]
    DIRTY_CHECK -->|No| DIRTY_SUFFIX["version-{8char-hash}-dirty"] 
    
    PROD_VERSION --> FINAL_VERSION["version 3.0.9"]
    VERSION_SUFFIX --> FINAL_VERSION
    DIRTY_SUFFIX --> FINAL_VERSION
    
    FINAL_VERSION --> JCOMMANDER_SELECT{"Set JCommander Version"}
    JCOMMANDER_SELECT -->|Development| JCOMM_148["JCommander 1.48"]
    JCOMMANDER_SELECT -->|Release| JCOMM_164["JCommander 1.64"]
```

Sources: [build.gradle:33-59](), [build.gradle:85-90](), [build.gradle:123]()

## Maven Publication and Artifacts

The build system generates multiple types of artifacts for different use cases:

### Fat JARs for Command Line Usage

Both `smali` and `baksmali` generate self-contained executable JARs through the `fatJar` task:

- **smali**: Creates `smali-{version}-fat.jar` with `Main-Class: com.android.tools.smali.smali.Main`
- **baksmali**: Creates `baksmali-{version}-fat.jar` with `Main-Class: com.android.tools.smali.baksmali.Main`

### Maven Artifacts

All components in `maven_release_projects` are published to Google Maven with these coordinates:

| Component | Artifact ID | Description |
|-----------|-------------|-------------|
| smali | `smali` | Assembler tool and API |
| baksmali | `smali-baksmali` | Disassembler tool and API |  
| dexlib2 | `smali-dexlib2` | Core DEX manipulation library |
| util | `smali-util` | Shared utility components |

### ProGuard Optimization

Release builds include ProGuard optimization to reduce JAR size while preserving essential entry points:

- Keep main class methods: `public static void main(java.lang.String[])`
- Keep JCommander classes and enum methods
- Exclude Guava warnings from output

Sources: [build.gradle:71](), [smali/build.gradle:100-118](), [baksmali/build.gradle:63-81](), [smali/build.gradle:148-170](), [baksmali/build.gradle:99-122](), [README.md:5-11]()

## Code Generation and Language Processing

The `smali` module includes sophisticated code generation for parsing Smali assembly language:

```mermaid
graph TD
    subgraph "Source Files"
        GRAMMAR["smaliParser.g<br/>ANTLR Grammar"]
        LEXER_SPEC["smaliLexer.jflex<br/>JFlex Specification"]
        WALKER["smaliTreeWalker.g<br/>ANTLR Tree Walker"]
    end
    
    subgraph "Code Generation Tasks"
        ANTLR_TASK["generateGrammarSource<br/>ANTLR Plugin"]
        JFLEX_TASK["jflex<br/>JFlex Plugin"]
    end
    
    subgraph "Generated Code"
        PARSER_JAVA["smaliParser.java<br/>Generated Parser"]
        LEXER_JAVA["smaliLexer.java<br/>Generated Lexer"] 
        WALKER_JAVA["smaliTreeWalker.java<br/>Generated Walker"]
        TOKENS["*.tokens<br/>Token Definitions"]
    end
    
    subgraph "Build Integration"
        RESOURCES["processResources<br/>Include .tokens files"]
        COMPILE["compileJava<br/>Compile generated code"]
    end
    
    GRAMMAR --> ANTLR_TASK
    WALKER --> ANTLR_TASK
    LEXER_SPEC --> JFLEX_TASK
    
    ANTLR_TASK --> PARSER_JAVA
    ANTLR_TASK --> WALKER_JAVA
    ANTLR_TASK --> TOKENS
    JFLEX_TASK --> LEXER_JAVA
    
    TOKENS --> RESOURCES
    PARSER_JAVA --> COMPILE
    LEXER_JAVA --> COMPILE
    WALKER_JAVA --> COMPILE
```

Sources: [smali/build.gradle:31-32](), [smali/build.gradle:95-97](), [smali/build.gradle:125-131](), [smali/build.gradle:56-58]()

## Integration with Android Build System

The project includes Android.bp files for integration with the Android Open Source Project (AOSP) build system, enabling the tools to be built as part of the Android platform. The Gradle build system serves as the primary development and release mechanism, while Android.bp provides AOSP compatibility.

For detailed information about each component's specific functionality and implementation details, refer to the individual component documentation: [smali Assembler](#2.1), [baksmali Disassembler](#2.2), [dexlib2 Library](#2.3), and [Utility Components](#2.4).

Sources: [build.gradle:1-211](), [README.md:1-85]()

---

