<!-- source: DeepWiki mcp.deepwiki.com · repo leibnitz27/cfr · page 9 Output Generation · fetched 2026-11-16 -->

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

