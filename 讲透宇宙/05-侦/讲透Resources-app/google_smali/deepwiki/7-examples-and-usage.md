<!-- source: DeepWiki mcp.deepwiki.com · repo google/smali · page 7 Examples and Usage · fetched 2026-11-16 -->

# Examples and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/AnnotationTypes/Main.smali](examples/AnnotationTypes/Main.smali)
- [examples/AnnotationValues/AnnotationWithValues.smali](examples/AnnotationValues/AnnotationWithValues.smali)
- [examples/AnnotationValues/Enum.smali](examples/AnnotationValues/Enum.smali)
- [examples/AnnotationValues/Main.smali](examples/AnnotationValues/Main.smali)
- [examples/Enums/Enum.smali](examples/Enums/Enum.smali)
- [examples/HelloWorld/HelloWorld.smali](examples/HelloWorld/HelloWorld.smali)
- [examples/RecursiveAnnotation/Main.smali](examples/RecursiveAnnotation/Main.smali)
- [examples/RecursiveAnnotation/RecursiveAnnotation.smali](examples/RecursiveAnnotation/RecursiveAnnotation.smali)

</details>



This document provides practical examples and usage patterns for the smali toolkit, demonstrating common scenarios and best practices through real Smali code samples. The examples cover basic usage, advanced language features, and complete workflows from source code to execution.

For information about the core tools and their technical implementation, see [Core Tools and Libraries](#2). For details about Smali language processing, see [Smali Language Processing](#3).

## Purpose and Scope

The examples in this document demonstrate:
- Basic Smali syntax and structure through executable code samples
- Common programming patterns translated to Dalvik bytecode
- Complete workflows for assembling, packaging, and executing Smali code
- Advanced features including annotations, enums, and recursive structures
- Test cases and validation patterns used throughout the codebase

## Example Categories and Structure

The smali repository includes several categories of examples that demonstrate different aspects of the language and toolkit:

```mermaid
graph TB
    subgraph "Example Categories"
        BASIC["HelloWorld<br/>Basic Syntax & Execution"]
        ANNO["AnnotationTypes<br/>Annotation Processing"]
        ENUM["Enums<br/>Enumeration Definitions"]
        VALUES["AnnotationValues<br/>Complex Value Types"]
        RECURSIVE["RecursiveAnnotation<br/>Edge Cases"]
    end

    subgraph "Core Concepts Demonstrated"
        STRUCTURE["Class Structure<br/>.class, .super, .method"]
        REGISTERS["Register Management<br/>.registers, v0, v1, p0"]
        INSTRUCTIONS["Instruction Usage<br/>invoke-*, move-*, const-*"]
        METADATA["Metadata<br/>.annotation, .field, .param"]
    end

    subgraph "Execution Workflow"
        SMALI_SRC["example.smali<br/>Source Files"]
        ASSEMBLE["smali.jar a<br/>Assembly Process"]
        DEX_OUT["classes.dex<br/>Bytecode Output"]
        PACKAGE["zip/apk<br/>Packaging"]
        EXECUTE["dalvikvm<br/>Execution"]
    end

    BASIC --> STRUCTURE
    BASIC --> REGISTERS
    BASIC --> INSTRUCTIONS
    
    ANNO --> METADATA
    ENUM --> STRUCTURE
    VALUES --> METADATA
    RECURSIVE --> METADATA

    SMALI_SRC --> ASSEMBLE
    ASSEMBLE --> DEX_OUT
    DEX_OUT --> PACKAGE
    PACKAGE --> EXECUTE
```

Sources: [examples/HelloWorld/HelloWorld.smali:1-28](), [examples/AnnotationTypes/Main.smali:1-138](), [examples/Enums/Enum.smali:1-73]()

## Basic Hello World Example

The foundational example demonstrates essential Smali syntax and the complete workflow from source to execution:

### Class Structure and Method Definition

The `HelloWorld` class demonstrates basic Smali structure:

```mermaid
graph TB
    subgraph "HelloWorld.smali Structure"
        CLASS_DECL["LHelloWorld;<br/>Class Declaration"]
        SUPER_DECL["Ljava/lang/Object;<br/>Superclass"]
        MAIN_METHOD["main([Ljava/lang/String;)V<br/>Static Entry Point"]
    end

    subgraph "Method Implementation"
        REGISTERS[".registers 2<br/>Register Allocation"]
        SGET["sget-object v0<br/>System.out Access"]
        CONST["const-string v1<br/>String Literal"]
        INVOKE["invoke-virtual<br/>println() Call"]
        RETURN["return-void<br/>Method Exit"]
    end

    subgraph "Register Usage"
        R0["v0: PrintStream<br/>System.out"]
        R1["v1: String<br/>Hello World!"]
    end

    CLASS_DECL --> MAIN_METHOD
    SUPER_DECL --> CLASS_DECL
    MAIN_METHOD --> REGISTERS
    REGISTERS --> SGET
    SGET --> CONST
    CONST --> INVOKE
    INVOKE --> RETURN

    SGET --> R0
    CONST --> R1
    INVOKE --> R0
    INVOKE --> R1
```

Sources: [examples/HelloWorld/HelloWorld.smali:1-27]()

### Assembly and Execution Workflow

The example includes complete instructions for the build and execution process:

| Step | Command | Purpose |
|------|---------|---------|
| Assembly | `java -jar smali.jar a -o classes.dex HelloWorld.smali` | Convert Smali to DEX bytecode |
| Packaging | `zip HelloWorld.zip classes.dex` | Create executable package |
| Deployment | `adb push HelloWorld.zip /data/local` | Transfer to Android device |
| Execution | `adb shell dalvikvm -cp /data/local/HelloWorld.zip HelloWorld` | Run on Dalvik VM |

The workflow also includes memory optimization guidance for large assemblies: `java -Xmx512m -jar smali.jar HelloWorld.smali`.

Sources: [examples/HelloWorld/HelloWorld.smali:4-13]()

## Advanced Examples

### Annotation Processing

The annotation examples demonstrate comprehensive annotation usage across different contexts:

```mermaid
graph TB
    subgraph "Annotation Types Demonstrated"
        CLASS_ANN["@ClassAnnotation<br/>Class-level Metadata"]
        METHOD_ANN["@MethodAnnotation<br/>Method-level Metadata"]
        FIELD_ANN["@FieldAnnotation<br/>Field-level Metadata"]
        PARAM_ANN["@ParameterAnnotation<br/>Parameter-level Metadata"]
    end

    subgraph "Runtime Access Pattern"
        GET_CLASS["const-class v1, LMain;<br/>Class Reference"]
        GET_ANNOTATION["getAnnotation(Class)<br/>Reflection Access"]
        PRINT_RESULT["println(Object)<br/>Output Display"]
    end

    subgraph "Annotation Definitions"
        RUNTIME_ANN[".annotation runtime<br/>Runtime Retention"]
        PARAM_SYNTAX[".param p0<br/>.annotation runtime<br/>.end annotation<br/>.end param"]
    end

    CLASS_ANN --> GET_CLASS
    METHOD_ANN --> GET_CLASS
    FIELD_ANN --> GET_CLASS
    PARAM_ANN --> GET_CLASS

    GET_CLASS --> GET_ANNOTATION
    GET_ANNOTATION --> PRINT_RESULT

    CLASS_ANN --> RUNTIME_ANN
    PARAM_ANN --> PARAM_SYNTAX
```

Sources: [examples/AnnotationTypes/Main.smali:28-29](), [examples/AnnotationTypes/Main.smali:52-53](), [examples/AnnotationTypes/Main.smali:77-80](), [examples/AnnotationTypes/Main.smali:107-110]()

### Enumeration Implementation

The enum example shows the manual implementation required for Java enum equivalents in Smali:

```mermaid
graph TB
    subgraph "Enum Class Structure"
        ENUM_CLASS["LEnum;<br/>enum class"]
        ENUM_SUPER["Ljava/lang/Enum;<br/>Superclass"]
        VALUES_FIELD["$VALUES:[LEnum;<br/>Synthetic Field"]
        VALUE_FIELDS["VALUE1:LEnum;<br/>VALUE2:LEnum;<br/>Enum Constants"]
    end

    subgraph "Static Constructor Pattern"
        CLINIT["<clinit>()V<br/>Class Initializer"]
        CREATE_INSTANCES["new-instance<br/>invoke-direct <init>"]
        STORE_CONSTANTS["sput-object<br/>Store in Static Fields"]
        CREATE_ARRAY["new-array<br/>aput-object"]
        STORE_ARRAY["sput-object $VALUES"]
    end

    subgraph "Standard Methods"
        VALUEOF["valueOf(String)LEnum;<br/>String to Enum"]
        VALUES["values()[LEnum;<br/>All Values Array"]
        INIT["<init>(String;I)V<br/>Constructor"]
    end

    ENUM_CLASS --> ENUM_SUPER
    ENUM_CLASS --> VALUES_FIELD
    ENUM_CLASS --> VALUE_FIELDS

    CLINIT --> CREATE_INSTANCES
    CREATE_INSTANCES --> STORE_CONSTANTS
    STORE_CONSTANTS --> CREATE_ARRAY
    CREATE_ARRAY --> STORE_ARRAY

    ENUM_CLASS --> VALUEOF
    ENUM_CLASS --> VALUES
    ENUM_CLASS --> INIT
```

Sources: [examples/Enums/Enum.smali:1-2](), [examples/Enums/Enum.smali:7-10](), [examples/Enums/Enum.smali:12-49](), [examples/Enums/Enum.smali:57-73]()

### Complex Annotation Values

The annotation values examples demonstrate handling of various data types within annotations:

| Value Type | Smali Syntax | Example |
|------------|--------------|---------|
| Boolean | `booleanValue = false` | [examples/AnnotationValues/AnnotationWithValues.smali:50]() |
| Byte | `byteValue = 1t` | [examples/AnnotationValues/AnnotationWithValues.smali:51]() |
| Character | `charValue = '2'` | [examples/AnnotationValues/AnnotationWithValues.smali:52]() |
| String | `stringValue = "8"` | [examples/AnnotationValues/AnnotationWithValues.smali:58]() |
| Sub-annotation | `.subannotation LSubAnnotation; ... .end subannotation` | [examples/AnnotationValues/AnnotationWithValues.smali:59-61]() |
| Class Type | `typeValue = L10;` | [examples/AnnotationValues/AnnotationWithValues.smali:62]() |
| Method Reference | `methodValue = L10;->11()V` | [examples/AnnotationValues/AnnotationWithValues.smali:63]() |
| Enum Value | `.enum LEnum;->12:LEnum;` | [examples/AnnotationValues/AnnotationWithValues.smali:64]() |

Sources: [examples/AnnotationValues/AnnotationWithValues.smali:48-66]()

## Usage Patterns and Best Practices

### Register Management Patterns

Common register allocation patterns observed across examples:

```mermaid
graph LR
    subgraph "Register Allocation Strategies"
        SIMPLE[".registers 2<br/>Simple Methods"]
        MODERATE[".registers 4-6<br/>Moderate Complexity"]
        COMPLEX[".registers 6+<br/>Complex Operations"]
    end

    subgraph "Register Usage Conventions"
        SYSTEM_OUT["v0: System.out<br/>PrintStream Reference"]
        STRING_VALS["v1,v2: String Values<br/>Temporary Storage"]
        CLASS_REFS["v1,v2: Class References<br/>Reflection Operations"]
        ARRAY_OPS["v3,v4,v5: Array Operations<br/>Multi-step Processes"]
    end

    subgraph "Parameter Registers"
        P0["p0: First Parameter<br/>Method Arguments"]
        P1_P2["p1,p2: Additional Parameters<br/>Constructor Arguments"]
    end

    SIMPLE --> SYSTEM_OUT
    SIMPLE --> STRING_VALS
    MODERATE --> CLASS_REFS
    COMPLEX --> ARRAY_OPS

    P0 --> SIMPLE
    P1_P2 --> MODERATE
```

Sources: [examples/HelloWorld/HelloWorld.smali:18](), [examples/AnnotationTypes/Main.smali:32](), [examples/Enums/Enum.smali:13]()

### Method Invocation Patterns

Standard patterns for different types of method calls:

| Pattern | Syntax | Use Case |
|---------|--------|----------|
| Static Method | `invoke-static {}, LClass;->method()V` | Utility functions |
| Virtual Method | `invoke-virtual {v0, v1}, LClass;->method(LType;)V` | Instance methods |
| Constructor | `invoke-direct {v0, v1, v2}, LClass;-><init>(LType;I)V` | Object initialization |
| Super Constructor | `invoke-direct {p0, p1, p2}, LSuperClass;-><init>(LType;I)V` | Inheritance |

Sources: [examples/AnnotationTypes/Main.smali:15-23](), [examples/HelloWorld/HelloWorld.smali:24](), [examples/Enums/Enum.smali:19](), [examples/Enums/Enum.smali:53]()

### Error Handling and Edge Cases

The recursive annotation example demonstrates handling of problematic constructs:

```mermaid
graph TB
    subgraph "Recursive Annotation Structure"
        RECURSIVE_DEF["LRecursiveAnnotation;<br/>Interface Definition"]
        VALUE_METHOD["value()LRecursiveAnnotation;<br/>Self-referencing Method"]
        DEFAULT_VALUE[".subannotation LRecursiveAnnotation;<br/>value = .subannotation...<br/>Nested Self-reference"]
    end

    subgraph "Runtime Behavior"
        ANNOTATION_ACCESS["getAnnotation(Class)<br/>Reflection Access"]
        TOSTRING_CALL["toString()<br/>String Representation"]
        STACK_OVERFLOW["StackOverflowError<br/>Infinite Recursion"]
    end

    subgraph "Expected Output Pattern"
        NESTED_OUTPUT["@RecursiveAnnotation(value=@RecursiveAnnotation(<br/>...nested 20+ levels...<br/>java.lang.StackOverflowError)"]
    end

    RECURSIVE_DEF --> VALUE_METHOD
    VALUE_METHOD --> DEFAULT_VALUE
    
    ANNOTATION_ACCESS --> TOSTRING_CALL
    TOSTRING_CALL --> STACK_OVERFLOW
    STACK_OVERFLOW --> NESTED_OUTPUT
```

Sources: [examples/RecursiveAnnotation/RecursiveAnnotation.smali:5-17](), [examples/RecursiveAnnotation/Main.smali:4-5]()

## Test Case Patterns

The examples serve as both demonstrations and test cases, following consistent patterns:

### Expected Output Documentation

Each example includes expected output comments that serve as test assertions:

- **HelloWorld**: Direct console output verification
- **AnnotationTypes**: Structured annotation display format
- **AnnotationValues**: Complex value serialization format  
- **RecursiveAnnotation**: Error condition handling

### Execution Verification

Examples demonstrate complete execution cycles that can be automated for testing:

1. **Assembly**: `smali.jar` conversion to DEX format
2. **Packaging**: Archive creation for deployment
3. **Deployment**: Device/emulator transfer
4. **Execution**: Dalvik VM execution with output capture
5. **Verification**: Output comparison against expected results

Sources: [examples/HelloWorld/HelloWorld.smali:4-13](), [examples/AnnotationTypes/Main.smali:5-9](), [examples/AnnotationValues/Main.smali:4-5](), [examples/RecursiveAnnotation/Main.smali:4-5]()