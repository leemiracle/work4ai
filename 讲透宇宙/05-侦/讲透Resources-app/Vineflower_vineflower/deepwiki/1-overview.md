<!-- source: DeepWiki mcp.deepwiki.com · repo Vineflower/vineflower · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE/bugfix.md](.github/PULL_REQUEST_TEMPLATE/bugfix.md)
- [.github/PULL_REQUEST_TEMPLATE/enhancement.md](.github/PULL_REQUEST_TEMPLATE/enhancement.md)
- [ARCHITECTURE.md](ARCHITECTURE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE.md](LICENSE.md)
- [README.md](README.md)
- [src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java](src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java)
- [src/org/jetbrains/java/decompiler/main/ClassWriter.java](src/org/jetbrains/java/decompiler/main/ClassWriter.java)
- [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java](src/org/jetbrains/java/decompiler/main/ClassesProcessor.java)
- [src/org/jetbrains/java/decompiler/main/DecompilerContext.java](src/org/jetbrains/java/decompiler/main/DecompilerContext.java)
- [src/org/jetbrains/java/decompiler/main/Fernflower.java](src/org/jetbrains/java/decompiler/main/Fernflower.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleFileSaver.java](src/org/jetbrains/java/decompiler/main/decompiler/ConsoleFileSaver.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/DirectoryResultSaver.java](src/org/jetbrains/java/decompiler/main/decompiler/DirectoryResultSaver.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/SingleFileSaver.java](src/org/jetbrains/java/decompiler/main/decompiler/SingleFileSaver.java)
- [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java](src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java](src/org/jetbrains/java/decompiler/main/rels/NestedClassProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java](src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java](src/org/jetbrains/java/decompiler/modules/decompiler/StatEdge.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java](src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java](src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarVersionsGraph.java)
- [src/org/jetbrains/java/decompiler/modules/renamer/ConverterHelper.java](src/org/jetbrains/java/decompiler/modules/renamer/ConverterHelper.java)
- [src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java](src/org/jetbrains/java/decompiler/struct/gen/MethodDescriptor.java)
- [src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java](src/org/jetbrains/java/decompiler/struct/gen/generics/GenericMain.java)
- [src/org/jetbrains/java/decompiler/util/ZipFileCache.java](src/org/jetbrains/java/decompiler/util/ZipFileCache.java)
- [test/org/jetbrains/java/decompiler/SingleClassesTest.java](test/org/jetbrains/java/decompiler/SingleClassesTest.java)

</details>



Vineflower is a modern, general-purpose JVM decompiler focused on providing high-quality, readable Java source code from compiled bytecode. It is a direct continuation of the **Fernflower** project, incorporating improvements from **ForgeFlower**, **Quiltflower**, and other community forks. Vineflower supports all Java language features up to Java 21+, including records, sealed classes, switch expressions, and pattern matching [README.md:1-10]().

## Project Evolution and Ecosystem

Vineflower fits into the JVM ecosystem as an extensible, high-performance tool for reverse engineering, debugging, and analysis. It serves as the default engine for the Vineflower IntelliJ IDEA plugin [README.md:29-30]() and is used extensively in modding ecosystems like Fabric and Forge.

- **History**: Forked from Fernflower, with roots in ForgeFlower and Quiltflower [README.md:43-50]().
- **Language Support**: While primarily a Java decompiler, its plugin system allows for multi-language support, including **Kotlin** and **Scala** [src/org/jetbrains/java/decompiler/main/Fernflower.java:83-95]().
- **Integration**: Can be used as a CLI tool via `ConsoleDecompiler` [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:34-70]() or as a library via the `Fernflower` class [src/org/jetbrains/java/decompiler/main/Fernflower.java:34-40]().

## High-Level Architecture

Vineflower transforms bytecode through a multi-stage pipeline. The process begins with raw class parsing and ends with structured Java source code generation.

### The Decompilation Pipeline

The orchestrator for method-level decompilation is `MethodProcessor.codeToJava` (referenced in [src/org/jetbrains/java/decompiler/main/ClassWriter.java:55-55]()).

```mermaid
flowchart TD
    subgraph "Phase 1: Parsing"
        A["StructContext"] --> B["StructClass"]
        B --> C["StructMethod"]
    end
    
    subgraph "Phase 2: Control Flow"
        C --> D["ControlFlowGraph"]
        D --> E["DomHelper (Dominator Analysis)"]
    end
    
    subgraph "Phase 3: Structuring"
        E --> F["Statement Tree"]
        F --> G["StackVarsProcessor (Simplification)"]
    end
    
    subgraph "Phase 4: Expressions"
        G --> H["ExprProcessor"]
        H --> I["Exprent Tree"]
    end
    
    subgraph "Phase 5: Output"
        I --> J["ClassWriter"]
        J --> K["TextBuffer (Java Source)"]
    end

    Sources["Sources: src/org/jetbrains/java/decompiler/main/ClassWriter.java, src/org/jetbrains/java/decompiler/code/cfg/ControlFlowGraph.java, src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java"]
```

## Code Entity Space

Vineflower maps bytecode structures to a rich internal hierarchy of `Statement` and `Exprent` objects.

### Structural Components

| Class | Role | Source |
|-------|------|--------|
| `Fernflower` | Main entry point for library usage; manages `StructContext`. | [src/org/jetbrains/java/decompiler/main/Fernflower.java:34-34]() |
| `ClassesProcessor` | Handles class hierarchy, nested classes, and lambdas. | [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:44-44]() |
| `ClassNode` | Represents a class in the processing tree (ROOT, MEMBER, ANONYMOUS, etc). | [src/org/jetbrains/java/decompiler/main/ClassesProcessor.java:172-172]() |
| `StructClass` | The raw representation of a class file, including constant pool and attributes. | [src/org/jetbrains/java/decompiler/struct/StructClass.java]() |
| `VarProcessor` | Manages variable naming, type inference, and LVT mapping. | [src/org/jetbrains/java/decompiler/modules/decompiler/vars/VarProcessor.java]() |

### Statement and Expression System

The decompiler uses two primary trees to represent code: **Statements** (control flow) and **Exprents** (logic/values).

```mermaid
classDiagram
    class Statement {
        <<abstract>>
        +StatementType type
        +List~Exprent~ exprents
        +toJava()
    }
    Statement <|-- RootStatement
    Statement <|-- IfStatement
    Statement <|-- SwitchStatement
    Statement <|-- DoStatement
    Statement <|-- CatchStatement

    class Exprent {
        <<abstract>>
        +int type
        +toJava()
    }
    Exprent <|-- InvocationExprent
    Exprent <|-- VarExprent
    Exprent <|-- AssignmentExprent
    Exprent <|-- NewExprent
    Exprent <|-- FunctionExprent

    Statement "1" *-- "many" Exprent : contains
    
    Sources["Sources: src/org/jetbrains/java/decompiler/modules/decompiler/stats/Statement.java, src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java"]
```

## Key Features

- **Multi-Version Testing**: Vineflower uses a massive test suite (`SingleClassesTest`) covering Java 8 through Java 21+ patterns [test/org/jetbrains/java/decompiler/SingleClassesTest.java:13-100]().
- **Advanced Deobfuscation**: Includes `IdentifierConverter` and `PoolInterceptor` to handle renamed or obfuscated entities [src/org/jetbrains/java/decompiler/main/Fernflower.java:69-78]().
- **Flexible Output**: Supports saving to folders, JARs, or ZIPs via `IResultSaver` implementations like `DirectoryResultSaver` and `SingleFileSaver` [src/org/jetbrains/java/decompiler/main/decompiler/ConsoleDecompiler.java:158-178]().
- **Plugin System**: Allows third-party extensions to hook into the decompilation process via `PluginContext` and `LanguageSpec` [src/org/jetbrains/java/decompiler/main/Fernflower.java:83-89]().

## Configuration

Vineflower is highly configurable through `IFernflowerPreferences`. These options control everything from variable naming (`USE_DEBUG_VAR_NAMES`) to specific language feature recovery (`DECOMPILE_ENUM`, `PATTERN_MATCHING`) [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:11-184]().

- **Source Mapping**: `BYTECODE_SOURCE_MAPPING` enables mapping between original bytecode offsets and generated source lines [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:150-154]().
- **Simplification**: `TERNARY_CONSTANT_SIMPLIFICATION` and `SIMPLIFY_STACK_SECOND_PASS` control the aggressiveness of the expression cleaner [src/org/jetbrains/java/decompiler/main/extern/IFernflowerPreferences.java:174-178](), [src/org/jetbrains/java/decompiler/modules/decompiler/StackVarsProcessor.java:168-173]().

---

**Next Steps:**
- See **Getting Started** for installation and CLI usage.
- See **Architecture** for a deep dive into the `ControlFlowGraph` and `Statement` logic.

---

