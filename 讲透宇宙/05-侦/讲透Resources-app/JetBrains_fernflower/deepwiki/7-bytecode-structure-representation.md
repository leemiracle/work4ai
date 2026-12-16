<!-- source: DeepWiki mcp.deepwiki.com · repo JetBrains/fernflower · page 7 Bytecode Structure Representation · fetched 2026-11-16 -->

# Bytecode Structure Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/code/CodeConstants.java](src/org/jetbrains/java/decompiler/code/CodeConstants.java)
- [src/org/jetbrains/java/decompiler/code/Instruction.java](src/org/jetbrains/java/decompiler/code/Instruction.java)
- [src/org/jetbrains/java/decompiler/code/cfg/ExceptionRangeCFG.java](src/org/jetbrains/java/decompiler/code/cfg/ExceptionRangeCFG.java)
- [src/org/jetbrains/java/decompiler/main/AssertProcessor.java](src/org/jetbrains/java/decompiler/main/AssertProcessor.java)
- [src/org/jetbrains/java/decompiler/main/DecompilerContext.java](src/org/jetbrains/java/decompiler/main/DecompilerContext.java)
- [src/org/jetbrains/java/decompiler/main/decompiler/BaseDecompiler.java](src/org/jetbrains/java/decompiler/main/decompiler/BaseDecompiler.java)
- [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java](src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java)
- [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java](src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java)
- [src/org/jetbrains/java/decompiler/main/rels/NestedMemberAccess.java](src/org/jetbrains/java/decompiler/main/rels/NestedMemberAccess.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/ExceptionDeobfuscator.java](src/org/jetbrains/java/decompiler/modules/decompiler/deobfuscator/ExceptionDeobfuscator.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExprUtil.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAConstructorSparseEx.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java](src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java)
- [src/org/jetbrains/java/decompiler/struct/StructClass.java](src/org/jetbrains/java/decompiler/struct/StructClass.java)
- [src/org/jetbrains/java/decompiler/struct/StructMember.java](src/org/jetbrains/java/decompiler/struct/StructMember.java)
- [src/org/jetbrains/java/decompiler/struct/StructMethod.java](src/org/jetbrains/java/decompiler/struct/StructMethod.java)
- [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java](src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java)
- [src/org/jetbrains/java/decompiler/struct/consts/LinkConstant.java](src/org/jetbrains/java/decompiler/struct/consts/LinkConstant.java)
- [src/org/jetbrains/java/decompiler/struct/consts/PrimitiveConstant.java](src/org/jetbrains/java/decompiler/struct/consts/PrimitiveConstant.java)
- [src/org/jetbrains/java/decompiler/util/DotExporter.java](src/org/jetbrains/java/decompiler/util/DotExporter.java)
- [src/org/jetbrains/java/decompiler/util/StartEndPair.java](src/org/jetbrains/java/decompiler/util/StartEndPair.java)
- [src/org/jetbrains/java/decompiler/util/TextUtil.java](src/org/jetbrains/java/decompiler/util/TextUtil.java)

</details>



This document covers the low-level bytecode parsing and representation system in Fernflower. This system is responsible for reading Java bytecode (`.class` files) and converting them into internal data structures that can be processed by the decompilation pipeline.

For information about higher-level class and method processing, see [Class and Method Structure](#7.1). For details about constant pool parsing and context management, see [Constant Pool and Context Management](#7.2).

## Purpose and Scope

The bytecode structure representation layer provides the foundation for all decompilation operations by:

- Parsing raw bytecode according to the JVM class file format specification.
- Creating structured representations of classes, methods, fields, and attributes.
- Managing bytecode version compatibility and feature detection.
- Providing access to constant pool data and metadata.
- Supporting lazy loading for memory efficiency.

## Bytecode Format Overview

The system follows the standard JVM class file format. The bytecode structure is represented internally using several key components in the `org.jetbrains.java.decompiler.struct` package.

```mermaid
graph TB
    subgraph "JVM Class File Format"
        A["ClassFile"] --> B["Magic Number"]
        A --> C["Version Info"]
        A --> D["Constant Pool"]
        A --> E["Access Flags"]
        A --> F["this_class / super_class"]
        A --> G["interfaces[]"]
        A --> H["fields[]"]
        A --> I["methods[]"]
        A --> J["attributes[]"]
    end
    
    subgraph "Internal Representation"
        K["StructClass"]
        L["ConstantPool"]
        M["StructField"]
        N["StructMethod"]
        O["StructGeneralAttribute"]
    end
    
    A --> K
    D --> L
    H --> M
    I --> N
    J --> O
```

**Class File Structure Mapping**  
Sources: [src/org/jetbrains/java/decompiler/struct/StructClass.java:33-50](), [src/org/jetbrains/java/decompiler/struct/StructClass.java:52-103]()

The bytecode format maps directly to internal structures:

| Bytecode Component | Internal Class | Purpose |
|-------------------|----------------|---------|
| `class_file` | `StructClass` | Top-level class representation [src/org/jetbrains/java/decompiler/struct/StructClass.java:52]() |
| `constant_pool` | `ConstantPool` | String, numeric, and reference constants [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java:21]() |
| `field_info` | `StructField` | Field definitions and metadata |
| `method_info` | `StructMethod` | Method definitions and bytecode [src/org/jetbrains/java/decompiler/struct/StructMethod.java:107]() |
| `attribute_info` | `StructGeneralAttribute` | Additional metadata and annotations [src/org/jetbrains/java/decompiler/struct/attr/StructGeneralAttribute.java:1]() |

## Core Representation Classes

The bytecode representation system centers around several key classes that maintain the structural information from the original bytecode.

```mermaid
graph TB
    subgraph "Core Structure Classes"
        A["StructClass"]
        B["StructMember"]
        C["StructField"]
        D["StructMethod"]
        E["ConstantPool"]
        F["LazyLoader"]
    end
    
    subgraph "Logic & Processing"
        G["ClassWrapper"]
        H["MethodProcessorRunnable"]
        I["Instruction"]
    end
    
    B -- "extends" --- A
    B -- "extends" --- C
    B -- "extends" --- D
    A -- "contains" --- E
    A -- "uses" --- F
    
    G -- "wraps" --- A
    H -- "processes" --- D
    D -- "contains" --- I
```

**Structure Architecture**  
Sources: [src/org/jetbrains/java/decompiler/struct/StructClass.java:52](), [src/org/jetbrains/java/decompiler/struct/StructMember.java:29](), [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:29](), [src/org/jetbrains/java/decompiler/code/Instruction.java:7]()

### StructClass and StructMember

`StructClass` inherits from `StructMember`, which provides common functionality for access flags and attribute management [src/org/jetbrains/java/decompiler/struct/StructMember.java:29-36]().

**Key Features of StructClass:**
- **Qualified Name:** Maintains the internal JVM name of the class [src/org/jetbrains/java/decompiler/struct/StructClass.java:105]().
- **Member Collections:** Holds `VBStyleCollection` instances for fields and methods [src/org/jetbrains/java/decompiler/struct/StructClass.java:113-114]().
- **Attribute Access:** Provides methods to retrieve specific attributes like `StructRecordAttribute` for Java Records [src/org/jetbrains/java/decompiler/struct/StructClass.java:182-184]().

### Instruction Representation

Individual bytecode instructions are represented by the `Instruction` class [src/org/jetbrains/java/decompiler/code/Instruction.java:7]().
- **Opcode and Group:** Tracks the JVM opcode and its functional group (e.g., `GROUP_INVOCATION`) [src/org/jetbrains/java/decompiler/code/Instruction.java:34-35]().
- **Operands:** Stores raw operand data as an integer array [src/org/jetbrains/java/decompiler/code/Instruction.java:40]().
- **Jump/Switch Specialization:** Uses `JumpInstruction` or `SwitchInstruction` for control flow opcodes [src/org/jetbrains/java/decompiler/code/Instruction.java:12-20]().

## Bytecode Parsing Process

The parsing process transforms raw bytecode into structured representations via the `create` factory methods.

```mermaid
graph LR
    subgraph "Input"
        A["DataInputFullStream"]
    end
    
    subgraph "StructClass.create()"
        B["Read Magic/Version"]
        C["Parse ConstantPool"]
        D["Parse AccessFlags"]
        E["Parse Interfaces"]
        F["Parse Fields"]
        G["Parse Methods"]
        H["Parse Attributes"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
```

**Bytecode Parsing Pipeline**  
Sources: [src/org/jetbrains/java/decompiler/struct/StructClass.java:53-103]()

1. **Header Parsing:** Reads magic bytes and version numbers [src/org/jetbrains/java/decompiler/struct/StructClass.java:54-56]().
2. **Constant Pool:** The `ConstantPool` constructor handles complex multi-pass resolution of UTF8, Class, and Linkage constants [src/org/jetbrains/java/decompiler/struct/consts/ConstantPool.java:28-88]().
3. **Members:** Fields and methods are parsed using their respective `create` methods, passing the shared `ConstantPool` for reference resolution [src/org/jetbrains/java/decompiler/struct/StructClass.java:78-85]().

### Memory Management and Lazy Loading

To handle large codebases, Fernflower uses a `LazyLoader`. The `ConstantPool` can be released and reloaded on demand to save memory [src/org/jetbrains/java/decompiler/struct/StructClass.java:166-177]().

## Integration with Decompilation

Once the structural representation is loaded, it is wrapped by higher-level processors:

- **ClassWrapper:** Acts as a container for decompilation state, initializing `MethodWrapper` objects for every method in the `StructClass` [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:36-48]().
- **MethodProcessorRunnable:** Executes the actual transformation from `InstructionSequence` to `RootStatement` [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:96-103]().
- **SSA Construction:** Low-level structural data is used by `SSAUConstructorSparseEx` to build the variable version graphs [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:81-85]().

Sources: [src/org/jetbrains/java/decompiler/main/rels/ClassWrapper.java:29-48](), [src/org/jetbrains/java/decompiler/main/rels/MethodProcessorRunnable.java:96-103](), [src/org/jetbrains/java/decompiler/modules/decompiler/sforms/SSAUConstructorSparseEx.java:38-85]()

---

