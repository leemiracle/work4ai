<!-- source: DeepWiki mcp.deepwiki.com · repo apache/groovy · page 8 Developer Tools · fetched 2026-11-17 -->

# Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [NOTICE](NOTICE)
- [notices/NOTICE-BASE](notices/NOTICE-BASE)
- [notices/NOTICE-BINZIP](notices/NOTICE-BINZIP)
- [notices/NOTICE-GROOID](notices/NOTICE-GROOID)
- [notices/NOTICE-GROOIDJARJAR](notices/NOTICE-GROOIDJARJAR)
- [notices/NOTICE-JARJAR](notices/NOTICE-JARJAR)
- [notices/NOTICE-SDK](notices/NOTICE-SDK)
- [src/bin/grape](src/bin/grape)
- [src/bin/grape.bat](src/bin/grape.bat)
- [src/bin/groovy](src/bin/groovy)
- [src/bin/groovy.bat](src/bin/groovy.bat)
- [src/bin/groovyConsole](src/bin/groovyConsole)
- [src/bin/groovyConsole.bat](src/bin/groovyConsole.bat)
- [src/bin/groovyc](src/bin/groovyc)
- [src/bin/groovyc.bat](src/bin/groovyc.bat)
- [src/bin/groovydoc](src/bin/groovydoc)
- [src/bin/groovydoc.bat](src/bin/groovydoc.bat)
- [src/bin/groovysh](src/bin/groovysh)
- [src/bin/groovysh.bat](src/bin/groovysh.bat)
- [src/bin/java2groovy](src/bin/java2groovy)
- [src/bin/startGroovy](src/bin/startGroovy)
- [src/bin/startGroovy.bat](src/bin/startGroovy.bat)
- [src/conf/groovy-starter.conf](src/conf/groovy-starter.conf)
- [src/main/java/groovy/ui/GroovyMain.java](src/main/java/groovy/ui/GroovyMain.java)
- [src/main/java/org/codehaus/groovy/tools/FileSystemCompiler.java](src/main/java/org/codehaus/groovy/tools/FileSystemCompiler.java)
- [subprojects/groovy-console/NOTICE](subprojects/groovy-console/NOTICE)

</details>



The Apache Groovy ecosystem provides a comprehensive suite of tools designed to facilitate script execution, interactive development, documentation generation, and build system integration. These tools are primarily exposed via shell scripts and batch files in the `src/bin` directory, which bootstrap the JVM with the necessary Groovy environment.

### Tool Orchestration Architecture

Most Groovy developer tools follow a common bootstrap pattern using `startGroovy` (UNIX) or `startGroovy.bat` (Windows). These scripts handle `JAVA_HOME` detection, classpath construction, and environment-specific configurations like Cygwin or MSYS path conversion [src/bin/startGroovy:96-158]().

The following diagram illustrates how the various entry points interact with the core bootstrap logic to launch specific tool implementations.

**Groovy Tool Entry Point Mapping**
```mermaid
graph TD
    subgraph "Shell Entry Points (src/bin)"
        bin_groovy["groovy"]
        bin_groovyc["groovyc"]
        bin_groovysh["groovysh"]
        bin_console["groovyConsole"]
        bin_doc["groovydoc"]
    end

    subgraph "Bootstrap Layer"
        START["startGroovy / startGroovy.bat"]
        CONF["groovy-starter.conf"]
    end

    subgraph "Code Entity Space"
        Main["groovy.ui.GroovyMain"]
        FSC["org.codehaus.groovy.tools.FileSystemCompiler"]
        GSH["org.apache.groovy.groovysh.Main"]
        GCon["groovy.console.ui.Console"]
        GDoc["org.codehaus.groovy.tools.groovydoc.Main"]
    end

    bin_groovy --> START
    bin_groovyc --> START
    bin_groovysh --> START
    bin_console --> START
    bin_doc --> START

    START --> Main
    START --> FSC
    START --> GSH
    START --> GCon
    START --> GDoc
    
    Main -.->|Uses| CONF
```
Sources: [src/bin/startGroovy:28-164](), [src/bin/startGroovy.bat:110-145](), [src/main/java/groovy/ui/GroovyMain.java:69-119](), [src/main/java/org/codehaus/groovy/tools/FileSystemCompiler.java:57-91]()

---

### Groovy Shell (`groovysh`)
The Groovy Shell is an interactive command-line application (REPL) that allows for evaluating Groovy expressions, defining classes, and running scripts in a persistent session. It leverages JLine for advanced terminal features like tab completion and command history.

For details, see [Groovy Shell (groovysh)](#8.1).

### Groovy Console (`groovy-console`)
The Groovy Console is a Swing-based graphical interface. It provides a specialized editor for writing and executing Groovy scripts. Key features include an Abstract Syntax Tree (AST) browser for inspecting the compilation process and an Object Browser for runtime inspection of variables.

For details, see [Groovy Console (groovy-console)](#8.2).

### GroovyDoc (`groovy-groovydoc`)
GroovyDoc is the documentation generator for Groovy, analogous to Java's Javadoc. It is capable of parsing both Groovy and Java source files to produce HTML documentation. It utilizes a visitor pattern to traverse the AST and GString-based templates for output generation.

For details, see [GroovyDoc (groovy-groovydoc)](#8.3).

### Compiler Tools and Ant Integration
The Groovy compiler (`groovyc`) is the primary tool for translating Groovy source code into JVM bytecode. It supports "joint compilation," allowing Groovy and Java files to be compiled in a single pass where they can mutually reference each other.

**Compiler Logic Association**
```mermaid
graph LR
    subgraph "CLI Layer"
        FSCCLI["FileSystemCompiler.main()"]
    end

    subgraph "Logic Layer"
        CU["CompilationUnit"]
        JACU["JavaAwareCompilationUnit"]
        CO["CompilationOptions"]
    end

    subgraph "Configuration"
        CC["CompilerConfiguration"]
    end

    FSCCLI --> CO
    CO --> CC
    CC --> JACU
    JACU --|> CU
```
Sources: [src/main/java/org/codehaus/groovy/tools/FileSystemCompiler.java:178-198](), [src/main/java/org/codehaus/groovy/tools/FileSystemCompiler.java:83-91]()

Key components include:
*   **FileSystemCompiler**: The command-line driver for `groovyc` [src/main/java/org/codehaus/groovy/tools/FileSystemCompiler.java:57-62]().
*   **GroovyMain**: The entry point for the `groovy` command, which executes scripts directly from the command line or files [src/main/java/groovy/ui/GroovyMain.java:69-71]().
*   **Ant Integration**: Tasks that allow `groovyc` to be embedded within Apache Ant build pipelines.

For details, see [Compiler Tools and Ant Integration](#8.4).

---

### Summary Table of Developer Tools

| Tool | CLI Command | Primary Class | Purpose |
| :--- | :--- | :--- | :--- |
| **Interpreter** | `groovy` | `groovy.ui.GroovyMain` | Executes scripts and simple one-liners [src/main/java/groovy/ui/GroovyMain.java:190-195]() |
| **Compiler** | `groovyc` | `org.codehaus.groovy.tools.FileSystemCompiler` | Compiles Groovy source to `.class` files [src/main/java/org/codehaus/groovy/tools/FileSystemCompiler.java:55-57]() |
| **REPL** | `groovysh` | `org.apache.groovy.groovysh.Main` | Interactive shell for Groovy experimentation |
| **GUI Console** | `groovyConsole` | `groovy.console.ui.Console` | Swing-based editor and AST inspector |
| **Doc Gen** | `groovydoc` | `org.codehaus.groovy.tools.groovydoc.Main` | Generates API documentation from source |
| **Dependency** | `grape` | `groovy.ui.GroovyMain` | CLI for the Grape dependency manager |

Sources: [src/main/java/groovy/ui/GroovyMain.java:69-195](), [src/main/java/org/codehaus/groovy/tools/FileSystemCompiler.java:55-130](), [src/bin/startGroovy:160-164]()

---

