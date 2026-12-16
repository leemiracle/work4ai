<!-- source: DeepWiki mcp.deepwiki.com · repo leibnitz27/cfr · page 5 Class File System · fetched 2026-11-16 -->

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

