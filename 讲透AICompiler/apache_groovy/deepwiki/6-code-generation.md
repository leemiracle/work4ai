<!-- source: DeepWiki mcp.deepwiki.com · repo apache/groovy · page 6 Code Generation · fetched 2026-11-17 -->

# Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/groovy/util/FactoryBuilderSupport.java](src/main/java/groovy/util/FactoryBuilderSupport.java)
- [src/main/java/org/codehaus/groovy/ast/tools/GeneralUtils.java](src/main/java/org/codehaus/groovy/ast/tools/GeneralUtils.java)
- [src/main/java/org/codehaus/groovy/classgen/EnumCompletionVisitor.java](src/main/java/org/codehaus/groovy/classgen/EnumCompletionVisitor.java)
- [src/main/java/org/codehaus/groovy/classgen/EnumVisitor.java](src/main/java/org/codehaus/groovy/classgen/EnumVisitor.java)
- [src/main/java/org/codehaus/groovy/control/SourceExtensionHandler.java](src/main/java/org/codehaus/groovy/control/SourceExtensionHandler.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/ExtensionModule.java](src/main/java/org/codehaus/groovy/runtime/m12n/ExtensionModule.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/ExtensionModuleRegistry.java](src/main/java/org/codehaus/groovy/runtime/m12n/ExtensionModuleRegistry.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/ExtensionModuleScanner.java](src/main/java/org/codehaus/groovy/runtime/m12n/ExtensionModuleScanner.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/MetaInfExtensionModule.java](src/main/java/org/codehaus/groovy/runtime/m12n/MetaInfExtensionModule.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/PropertiesModuleFactory.java](src/main/java/org/codehaus/groovy/runtime/m12n/PropertiesModuleFactory.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/SimpleExtensionModule.java](src/main/java/org/codehaus/groovy/runtime/m12n/SimpleExtensionModule.java)
- [src/main/java/org/codehaus/groovy/runtime/m12n/StandardPropertiesModuleFactory.java](src/main/java/org/codehaus/groovy/runtime/m12n/StandardPropertiesModuleFactory.java)
- [src/main/java/org/codehaus/groovy/transform/ASTTransformationCollectorCodeVisitor.java](src/main/java/org/codehaus/groovy/transform/ASTTransformationCollectorCodeVisitor.java)
- [src/main/java/org/codehaus/groovy/transform/ASTTransformationVisitor.java](src/main/java/org/codehaus/groovy/transform/ASTTransformationVisitor.java)
- [src/main/java/org/codehaus/groovy/transform/AbstractASTTransformation.java](src/main/java/org/codehaus/groovy/transform/AbstractASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/BuilderASTTransformation.java](src/main/java/org/codehaus/groovy/transform/BuilderASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/DelegateASTTransformation.java](src/main/java/org/codehaus/groovy/transform/DelegateASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/EqualsAndHashCodeASTTransformation.java](src/main/java/org/codehaus/groovy/transform/EqualsAndHashCodeASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/ImmutableASTTransformation.java](src/main/java/org/codehaus/groovy/transform/ImmutableASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/LazyASTTransformation.java](src/main/java/org/codehaus/groovy/transform/LazyASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/LogASTTransformation.java](src/main/java/org/codehaus/groovy/transform/LogASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/MapConstructorASTTransformation.java](src/main/java/org/codehaus/groovy/transform/MapConstructorASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/NamedVariantASTTransformation.java](src/main/java/org/codehaus/groovy/transform/NamedVariantASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/SortableASTTransformation.java](src/main/java/org/codehaus/groovy/transform/SortableASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/ToStringASTTransformation.java](src/main/java/org/codehaus/groovy/transform/ToStringASTTransformation.java)
- [src/main/java/org/codehaus/groovy/transform/TupleConstructorASTTransformation.java](src/main/java/org/codehaus/groovy/transform/TupleConstructorASTTransformation.java)
- [src/resources/META-INF/groovy/org.codehaus.groovy.source.Extensions](src/resources/META-INF/groovy/org.codehaus.groovy.source.Extensions)
- [src/test/groovy/bugs/Groovy3839.groovy](src/test/groovy/bugs/Groovy3839.groovy)
- [src/test/groovy/bugs/Groovy9238.groovy](src/test/groovy/bugs/Groovy9238.groovy)

</details>



This page describes Apache Groovy's compile-time code generation capabilities, which are primarily implemented through Abstract Syntax Tree (AST) transformations. Code generation in Groovy allows developers to reduce boilerplate by automatically generating commonly needed code patterns such as constructors, equals/hashCode implementations, and property change support.

For information about AST processing and structure, see [AST (Abstract Syntax Tree) Processing](#2.2). For information about bytecode generation from AST, see [Bytecode Generation](#2.3).

## Overview of Code Generation in Groovy

Groovy's code generation system transforms source code during compilation by manipulating the Abstract Syntax Tree (AST). This is primarily achieved through annotations that trigger AST transformations, which inject methods, fields, and other code elements into classes.

```mermaid
flowchart TB
    subgraph "Code Generation Process"
        direction TB
        Source["Source Code\nwith Annotations"] --> Parser["Groovy Parser"]
        Parser --> ASTBuilding["AST Building"]
        ASTBuilding --> AST["Abstract Syntax Tree"]
        AST --> ASTTransform["AST Transformations"]
        ASTTransform --> ModifiedAST["Modified AST\nwith Generated Code"]
        ModifiedAST --> BytecodeGen["Bytecode Generation"]
        BytecodeGen --> ClassFile["Class Files (.class)"]
    end
```

Sources: [src/main/java/org/codehaus/groovy/transform/AbstractASTTransformation.java:62-125](), [src/main/java/org/codehaus/groovy/transform/TupleConstructorASTTransformation.java:127-147]()

## AST Transformation Framework

AST transformations are the backbone of Groovy's code generation. They intercept the compilation process after the AST is built but before bytecode is generated, allowing for programmatic modifications to the code structure. The `ASTTransformationVisitor` manages the invocation of these transformations during specific `CompilePhase` steps.

```mermaid
classDiagram
    class ASTTransformation {
        <<interface>>
        +visit(ASTNode[] nodes, SourceUnit source)
    }
    class AbstractASTTransformation {
        #SourceUnit sourceUnit
        +visit(ASTNode[] nodes, SourceUnit source)
        #init(ASTNode[] nodes, SourceUnit source)
        #addError(String msg, ASTNode node)
    }
    class SpecificTransformation {
        +visit(ASTNode[] nodes, SourceUnit source)
    }
    
    ASTTransformation <|-- AbstractASTTransformation
    AbstractASTTransformation <|-- SpecificTransformation
    SpecificTransformation <|-- ToStringASTTransformation
    SpecificTransformation <|-- EqualsAndHashCodeASTTransformation
    SpecificTransformation <|-- TupleConstructorASTTransformation
    SpecificTransformation <|-- ImmutableASTTransformation
    SpecificTransformation <|-- MapConstructorASTTransformation

    class ASTTransformationVisitor {
        -CompilePhase phase
        +visitClass(ClassNode classNode)
        +invokeTransformsForClass(CompilePhase phase, ASTTransformationsContext context, SourceUnit source, ClassNode classNode)$
    }
```

For details, see [AST Transformations](#6.1).

Sources: [src/main/java/org/codehaus/groovy/transform/AbstractASTTransformation.java:62-125](), [src/main/java/org/codehaus/groovy/transform/ASTTransformationVisitor.java:82-109](), [src/main/java/org/codehaus/groovy/transform/ToStringASTTransformation.java:82-98](), [src/main/java/org/codehaus/groovy/transform/EqualsAndHashCodeASTTransformation.java:100-122]()

## GeneralUtils: The Code Generation Toolkit

The `GeneralUtils` class provides utility methods that make generating AST nodes easier. It offers factory methods for creating various AST elements, which are used extensively by AST transformations to build code structures.

```mermaid
flowchart TB
    subgraph "GeneralUtils [org.codehaus.groovy.ast.tools.GeneralUtils]"
        direction TB
        ExpressionMethods["Expression Factory Methods\n- constX(value)\n- varX(name)\n- propX(owner, property)\n- callX(receiver, method, args)\n- binX(left, operator, right)"]
        
        StatementMethods["Statement Factory Methods\n- stmt(expression)\n- returnS(expression)\n- ifS(condition, trueStmt)\n- ifElseS(condition, trueStmt, falseStmt)\n- block(statements...)"]
        
        ClassElements["Class Element Methods\n- param(type, name)\n- params(parameters...)\n- declS(target, init)"]
        
        ExpressionMethods --- StatementMethods
        StatementMethods --- ClassElements
    end
```

Sources: [src/main/java/org/codehaus/groovy/ast/tools/GeneralUtils.java:102-128](), [src/main/java/org/codehaus/groovy/ast/tools/GeneralUtils.java:132-156]()

## Common Code-Generating Annotations

Groovy provides several annotations that trigger code generation for common patterns. Most of these transformations are applied during the `CANONICALIZATION` phase.

| Annotation | Purpose | Implementation Class |
|------------|---------|-------------------|
| `@ToString` | Generate string representation | `ToStringASTTransformation` |
| `@EqualsAndHashCode` | Generate equality methods | `EqualsAndHashCodeASTTransformation` |
| `@TupleConstructor` | Generate positional constructors | `TupleConstructorASTTransformation` |
| `@MapConstructor` | Generate map-based constructors | `MapConstructorASTTransformation` |
| `@Immutable` | Create immutable classes | `ImmutableASTTransformation` |
| `@Delegate` | Delegate method calls to a field/method | `DelegateASTTransformation` |
| `@NamedVariant` | Generate Map-based method overloads | `NamedVariantASTTransformation` |

Sources: [src/main/java/org/codehaus/groovy/transform/ToStringASTTransformation.java:81-86](), [src/main/java/org/codehaus/groovy/transform/EqualsAndHashCodeASTTransformation.java:99-103](), [src/main/java/org/codehaus/groovy/transform/ImmutableASTTransformation.java:93-99](), [src/main/java/org/codehaus/groovy/transform/DelegateASTTransformation.java:88-93]()

## Constructor Generation

Groovy can automatically generate various constructor types based on annotations:

### Tuple Constructors
`@TupleConstructor` generates constructors that accept arguments in the same order as the properties are defined in the class. It uses `GeneralUtils` methods like `assignS` and `params` to construct the logic.

Sources: [src/main/java/org/codehaus/groovy/transform/TupleConstructorASTTransformation.java:98-147](), [src/main/java/org/codehaus/groovy/transform/TupleConstructorASTTransformation.java:73-89]()

### Map Constructors
`@MapConstructor` generates a constructor that accepts a `Map` of property name/value pairs. It often utilizes a `PropertyHandler` to validate and process attributes.

Sources: [src/main/java/org/codehaus/groovy/transform/MapConstructorASTTransformation.java:68-117](), [src/main/java/org/codehaus/groovy/transform/MapConstructorASTTransformation.java:130-138]()

## Property Access and Lifecycle

### Equals and HashCode
The `EqualsAndHashCodeASTTransformation` generates `equals()` and `hashCode()` methods. It can optionally include a `canEqual()` method for better inheritance support and supports caching the hash code in a private field.

Sources: [src/main/java/org/codehaus/groovy/transform/EqualsAndHashCodeASTTransformation.java:124-140](), [src/main/java/org/codehaus/groovy/transform/EqualsAndHashCodeASTTransformation.java:109-116]()

### Immutable Classes
The `@Immutable` transformation (implemented by `ImmutableASTTransformation`) enforces finality on fields and adjusts properties for immutability, often delegating parts of the generation to `TupleConstructorASTTransformation`.

Sources: [src/main/java/org/codehaus/groovy/transform/ImmutableASTTransformation.java:129-153](), [src/main/java/org/codehaus/groovy/transform/ImmutableASTTransformation.java:93-94]()

## Specialized Code Generation

### Enum Handling
Groovy provides specialized visitors for enums. `EnumVisitor` adds standard fields like `$VALUES` and methods like `values()`. `EnumCompletionVisitor` ensures that enum constructors properly call the super constructor with `String` and `int` arguments required by `java.lang.Enum`.

Sources: [src/main/java/org/codehaus/groovy/classgen/EnumVisitor.java:88-121](), [src/main/java/org/codehaus/groovy/classgen/EnumCompletionVisitor.java:54-89](), [src/main/java/org/codehaus/groovy/classgen/EnumCompletionVisitor.java:122-161]()

## Macro System

In addition to standard AST transformations, Groovy provides a Macro system that allows developers to write AST manipulations using Groovy code rather than manually constructing AST nodes.

For details, see [Macro System](#6.2).

Sources: [src/main/java/org/codehaus/groovy/ast/tools/GeneralUtils.java:103-114]() (Utility context)

---

