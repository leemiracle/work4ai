<!-- source: DeepWiki mcp.deepwiki.com · repo JetBrains/fernflower · page 3 Expression System · fetched 2026-11-16 -->

# Expression System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AnnotationExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/AnnotationExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ArrayExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ArrayExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssertExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssertExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExitExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/ExitExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FieldExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/FieldExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/IfExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/IfExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/MonitorExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/MonitorExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/SwitchExprent.java)
- [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java](src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java)

</details>



The Expression System is the core abstraction layer that represents Java expressions as an internal AST during the decompilation process. It provides a structured hierarchy of expression types that correspond to different Java language constructs, handles type inference and checking, and generates readable Java source code.

For information about statement processing and control flow reconstruction, see [Statement Processing](#4). For details about variable analysis and SSA construction, see [Variable Analysis and SSA](#6).

## Expression Hierarchy

The expression system is built around a polymorphic hierarchy rooted in the abstract `Exprent` class [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:36](). Each expression type corresponds to specific Java language constructs and bytecode patterns.

### Core Expression Types

```mermaid
graph TD
    Exprent["Exprent<br/>Base abstract class"]
    
    Exprent --> ArrayExprent["ArrayExprent<br/>Array access: arr[idx]"]
    Exprent --> AssignmentExprent["AssignmentExprent<br/>Assignments: a = b, a += b"]
    Exprent --> ConstExprent["ConstExprent<br/>Literals: 42, 'hello', null"]
    Exprent --> ExitExprent["ExitExprent<br/>return/throw statements"]
    Exprent --> FieldExprent["FieldExprent<br/>Field access: obj.field"]
    Exprent --> FunctionExprent["FunctionExprent<br/>Operations: +, -, cast, instanceof"]
    Exprent --> InvocationExprent["InvocationExprent<br/>Method calls: obj.method()"]
    Exprent --> NewExprent["NewExprent<br/>Object creation: new Class()"]
    Exprent --> SwitchExprent["SwitchExprent<br/>Switch expressions"]
    Exprent --> VarExprent["VarExprent<br/>Variable references: var"]
    
    InvocationExprent --> |"invocationType"| StaticCall["INVOKE_STATIC"]
    InvocationExprent --> |"invocationType"| VirtualCall["INVOKE_VIRTUAL"]
    InvocationExprent --> |"invocationType"| SpecialCall["INVOKE_SPECIAL"]
    InvocationExprent --> |"invocationType"| InterfaceCall["INVOKE_INTERFACE"]
    InvocationExprent --> |"invocationType"| DynamicCall["INVOKE_DYNAMIC"]
    
    NewExprent --> |"anonymous=true"| AnonymousClass["Anonymous classes"]
    NewExprent --> |"lambda=true"| LambdaExpr["Lambda expressions"]
    NewExprent --> |"arrayDim > 0"| ArrayCreation["Array creation"]
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:41-55](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:44-48](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java:30-40]()

### Base Expression Functionality

The `Exprent` base class provides common functionality shared by all expression types:

| Method | Purpose |
|--------|---------|
| `getExprType()` | Returns the Java type of the expression [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:69]() |
| `getAllExprents()` | Gets child expressions for traversal [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:137]() |
| `copy()` | Creates deep copy of expression tree [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:148]() |
| `toJava()` | Generates Java source code [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:156]() |
| `replaceExprent()` | Replaces child expressions [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:160]() |
| `checkExprTypeBounds()` | Validates type constraints [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:86]() |
| `inferExprType()` | Infers generic types [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:79]() |

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:61-160]()

## Expression Processing Pipeline

Expressions flow through multiple processing stages during decompilation, from initial creation from bytecode to final code generation.

### Expression Creation and Processing Flow

```mermaid
graph LR
    Bytecode["Java Bytecode<br/>Instructions"] --> ExprProcessor["ExprProcessor<br/>Expression builder"]
    
    ExprProcessor --> Stack["Expression Stack<br/>ListStack&lt;Exprent&gt;"]
    Stack --> Creation["Expression Creation<br/>Constructor calls"]
    
    Creation --> InvocationExprent_new["new InvocationExprent()"]
    Creation --> ConstExprent_new["new ConstExprent()"]
    Creation --> VarExprent_new["new VarExprent()"]
    Creation --> FunctionExprent_new["new FunctionExprent()"]
    
    InvocationExprent_new --> Processing["Expression Processing"]
    ConstExprent_new --> Processing
    VarExprent_new --> Processing
    FunctionExprent_new --> Processing
    
    Processing --> TypeInference["Type Inference<br/>inferExprType()"]
    Processing --> TypeChecking["Type Checking<br/>checkExprTypeBounds()"]
    Processing --> Optimization["Expression Optimization"]
    
    TypeInference --> CodeGen["Code Generation<br/>toJava()"]
    TypeChecking --> CodeGen
    Optimization --> CodeGen
    
    CodeGen --> JavaSource["Java Source Code<br/>TextBuffer"]
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/ExprProcessor.java](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:74-78](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:79-88]()

## Type System Integration

The expression system integrates deeply with Java's type system, handling primitive types, objects, arrays, and generics.

### Type Inference and Checking

```mermaid
graph TD
    upperBound["VarType upperBound<br/>Context type constraint"]
    
    upperBound --> inferExprType["inferExprType(VarType upperBound)<br/>Infers generic types"]
    
    inferExprType --> InvocationInfer["InvocationExprent<br/>Method signature matching"]
    inferExprType --> NewInfer["NewExprent<br/>Constructor signature"]
    inferExprType --> VarInfer["VarExprent<br/>LVT signature lookup"]
    inferExprType --> FieldInfer["FieldExprent<br/>Field signature"]
    
    InvocationInfer --> GenericResolution["Generic Type Resolution<br/>Map&lt;VarType, VarType&gt;"]
    NewInfer --> GenericResolution
    VarInfer --> LVTLookup["Local Variable Table<br/>Signature resolution"]
    FieldInfer --> FieldSig["Field Signature<br/>Generic field types"]
    
    GenericResolution --> TypeBounds["checkExprTypeBounds()<br/>Type constraint validation"]
    LVTLookup --> TypeBounds
    FieldSig --> TypeBounds
    
    TypeBounds --> CheckTypesResult["CheckTypesResult<br/>Min/max type constraints"]
    
    CheckTypesResult --> VarProcessor["VarProcessor<br/>Variable type assignment"]
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:79-88](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:181-190](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java:90-103](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:73-86](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FieldExprent.java:67-82]()

### Generic Type Handling

The system handles Java generics through specialized processing in expressions that can have generic types:

| Expression Type | Generic Handling |
|----------------|------------------|
| `InvocationExprent` | Method signature matching with type parameter inference [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:181-190]() |
| `NewExprent` | Constructor generics and class type parameters [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java:90-103]() |
| `VarExprent` | Local variable table signature parsing [src/org/jetbrains/java/decompiler/modules/decompiler/exps/VarExprent.java:154-161]() |
| `FieldExprent` | Field signature generic type resolution [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FieldExprent.java:79-82]() |

For details, see [Expression Types](#3.1).

## Code Generation

Each expression type implements `toJava()` to generate readable Java source code with proper precedence, casting, and formatting.

### Code Generation Architecture

```mermaid
graph TD
    toJava["toJava(int indent, BytecodeMappingTracer tracer)<br/>Main generation method"]
    
    toJava --> Precedence["getPrecedence()<br/>Operator precedence"]
    toJava --> Casting["wrapInCast()<br/>Type casting logic"]
    toJava --> TextBuffer["TextBuffer<br/>Output accumulator"]
    
    Precedence --> ParenWrap["Parentheses Wrapping<br/>Based on precedence"]
    Casting --> TypeCast["Type Cast Generation<br/>(Type)expression"]
    
    ParenWrap --> SpecificGen["Expression-Specific Generation"]
    TypeCast --> SpecificGen
    TextBuffer --> SpecificGen
    
    SpecificGen --> InvocationGen["InvocationExprent.toJava()<br/>obj.method(args)"]
    SpecificGen --> ConstGen["ConstExprent.toJava()<br/>Literal formatting"]
    SpecificGen --> FunctionGen["FunctionExprent.toJava()<br/>Operator formatting"]
    SpecificGen --> VarGen["VarExprent.toJava()<br/>Variable names"]
```

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/Exprent.java:156]()

### Precedence and Parentheses Management

The system uses operator precedence to minimize unnecessary parentheses in generated code:

| Precedence Level | Operators | Expression Types |
|-----------------|-----------|------------------|
| 0 | Primary expressions | `VarExprent`, `FieldExprent`, array access |
| 1 | Unary operators, casts | `FunctionExprent` (unary), `NewExprent` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java:165]() |
| 2-3 | Multiplicative, additive | `FunctionExprent` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java:138-142]() |
| 4-12 | Shift, relational, logical | `FunctionExprent` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java:147-189]() |
| 13 | Assignment | `AssignmentExprent` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java:93]() |

Sources: [src/org/jetbrains/java/decompiler/modules/decompiler/exps/FunctionExprent.java:138-190](), [src/org/jetbrains/java/decompiler/modules/decompiler/exps/AssignmentExprent.java:93-95]()

## Advanced Expression Features

### Method Invocation and Dynamic Support
`InvocationExprent` supports standard calls as well as `INVOKE_DYNAMIC` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:89](). It manages parameter lists, instance mapping for virtual calls, and inferred types based on descriptors [src/org/jetbrains/java/decompiler/modules/decompiler/exps/InvocationExprent.java:107-136]().

### Constant Expression Optimization
`ConstExprent` provides sophisticated constant formatting, including character escapes [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java:48-56]() and recognition of mathematical constants like `Math.PI` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/ConstExprent.java:65-117]().

### Anonymous Class and Lambda Support
`NewExprent` handles modern Java constructs such as anonymous classes and lambdas by checking the `ClassNode` type from the `DecompilerContext` [src/org/jetbrains/java/decompiler/modules/decompiler/exps/NewExprent.java:55-63]().

For details on how expressions are simplified and transformed, see [Expression Processing](#3.2).

---

