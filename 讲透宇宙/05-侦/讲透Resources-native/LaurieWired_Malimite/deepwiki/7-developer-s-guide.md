<!-- source: DeepWiki mcp.deepwiki.com · repo LaurieWired/Malimite · page 7 Developer's Guide · fetched 2026-11-16 -->

# Developer's Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pom.xml](pom.xml)
- [src/main/java/com/lauriewired/malimite/Malimite.java](src/main/java/com/lauriewired/malimite/Malimite.java)

</details>



This guide provides essential information for developers who want to build, modify, or extend the Malimite application. It covers the development environment setup, project architecture, and key technical concepts needed to work with the codebase.

For specific instructions on building Malimite from source, see [Building from Source](#7.1). For a detailed breakdown of the codebase organization, see [Project Structure](#7.2). If you're looking to extend Malimite with new features, refer to [Extending Malimite](#7.3).

## Development Environment Requirements

Before working with the Malimite codebase, ensure your development environment meets the following requirements:

| Requirement | Details |
|-------------|---------|
| Java Development Kit | JDK 11 [pom.xml:13-14]() |
| Build System | Maven 4.0.0 [pom.xml:1-2]() |
| IDE | Any Java IDE (IntelliJ IDEA, Eclipse, VS Code) |
| Ghidra | Version 11.3.1 (required at runtime) |

Sources: [pom.xml:1-15]()

## Technology Stack Overview

The following diagram maps the high-level technology stack to the specific libraries defined in the project configuration.

### Technology to Code Entity Mapping
```mermaid
graph TD
    subgraph "Core & Build"
        Java["Java 11"]
        Maven["pom.xml"]
    end
    
    subgraph "UI Framework"
        FlatLaf["com.formdev:flatlaf"]
        RSyntax["com.fifesoft:rsyntaxtextarea"]
        Swing["javax.swing"]
    end
    
    subgraph "Data & Parsing"
        SQLite["org.xerial:sqlite-jdbc"]
        ANTLR["org.antlr:antlr4-maven-plugin"]
        JSON["org.json:json"]
        Plist["com.googlecode.plist:dd-plist"]
    end
    
    subgraph "Security"
        BC["org.bouncycastle:bcprov-jdk15on"]
    end
    
    Java --> Maven
    Maven --> FlatLaf
    Maven --> RSyntax
    FlatLaf --> Swing
    RSyntax --> Swing
    Maven --> SQLite
    Maven --> ANTLR
    Maven --> JSON
    Maven --> Plist
    Maven --> BC
```
Sources: [pom.xml:17-101](), [src/main/java/com/lauriewired/malimite/Malimite.java:3-14]()

## Project Build Configuration

Malimite uses Maven for building and dependency management. The build lifecycle is customized to handle specialized reverse engineering tasks:

1.  **ANTLR Generation**: The `antlr4-maven-plugin` processes grammars in `src/main/antlr4` and outputs Java source code to `com.lauriewired.malimite.decompile.antlr` [pom.xml:79-101]().
2.  **Source Management**: The `build-helper-maven-plugin` ensures the generated ANTLR code is included in the compilation path [pom.xml:103-122]().
3.  **Fat JAR Packaging**: The `maven-shade-plugin` creates an executable JAR. Crucially, it filters out signature files (`META-INF/*.RSA`, `*.SF`) to avoid security exceptions when bundling BouncyCastle and other signed libraries [pom.xml:137-167]().

The application entry point is defined as `com.lauriewired.malimite.Malimite` [pom.xml:161]().

Sources: [pom.xml:76-177]()

## High-Level Architecture

The architecture bridges the gap between the Java-based UI and the external Ghidra decompilation engine.

### System Architecture Diagram
```mermaid
graph TD
    subgraph "com.lauriewired.malimite"
        Main["Malimite.java"]
        UI["ui.AnalysisWindow"]
        Config["configuration.Config"]
    end
    
    subgraph "Decompilation Logic"
        Bridge["decompile.DecompilerBridge"]
        Parser["decompile.SyntaxParser"]
        DB["database.SQLiteDBHandler"]
    end
    
    subgraph "External Resources"
        Ghidra["Ghidra Headless"]
        Scripts["DumpClassData.java"]
    end

    Main --> UI
    UI --> Bridge
    Bridge --> Ghidra
    Ghidra --> Scripts
    Scripts --> DB
    UI --> DB
    UI --> Config
```
Sources: [src/main/java/com/lauriewired/malimite/Malimite.java:34-55](), [src/main/java/com/lauriewired/malimite/Malimite.java:81-93]()

## Key Component Interactions

The application initialization sequence is handled in `Malimite.java`. It loads the `Config` object, sets the global look-and-feel using `FlatLaf`, and initializes the main `JFrame` [src/main/java/com/lauriewired/malimite/Malimite.java:34-55]().

*   **Theme Management**: The `updateTheme` method dynamically switches between `FlatDarkLaf` and `FlatLightLaf`, then recursively updates all UI components and reapplies `SyntaxHighlighter` themes to `RSyntaxTextArea` instances [src/main/java/com/lauriewired/malimite/Malimite.java:99-123]().
*   **File Processing**: The `FileProcessing` utility is globally configured with the application's `Config` instance to handle path resolution and preference retrieval [src/main/java/com/lauriewired/malimite/Malimite.java:91]().

Sources: [src/main/java/com/lauriewired/malimite/Malimite.java:31-135]()

## Development Workflow

To build Malimite from source:

```bash
# Standard Maven build
mvn clean package
```

The build process:
1.  Generates ANTLR parser code [pom.xml:86]().
2.  Compiles Java 11 sources [pom.xml:130-132]().
3.  Bundles resources from `src/main/resources` [pom.xml:169-176]().
4.  Creates a "shaded" fat JAR with a manifest pointing to the `Malimite` main class [pom.xml:159-163]().

For more details, see [Building from Source](#7.1).

## Conclusion

This Developer's Guide provides an overview of the Malimite development environment and architecture. For deeper technical dives, refer to the subpages on [Project Structure](#7.2) and [Extending Malimite](#7.3).

---

