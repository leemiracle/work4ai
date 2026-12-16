<!-- source: DeepWiki mcp.deepwiki.com · repo leibnitz27/cfr · page 8 Expression System · fetched 2026-11-16 -->

# Expression System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/BadCompareRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op3rewriters/BadCompareRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java](src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/SyntheticAccessorRewriter.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/Expression.java](src/org/benf/cfr/reader/bytecode/analysis/parse/Expression.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/LValue.java](src/org/benf/cfr/reader/bytecode/analysis/parse/LValue.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/Statement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/Statement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/AbstractExpression.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/AbstractExpression.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/AssignmentExpression.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/AssignmentExpression.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/TernaryExpression.java](src/org/benf/cfr/reader/bytecode/analysis/parse/expression/TernaryExpression.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/AbstractLValue.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/AbstractLValue.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/ArrayVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/ArrayVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StackSSALabel.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StackSSALabel.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java](src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/AbstractStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/AbstractStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/AssignmentPreMutation.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/AssignmentPreMutation.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/AssignmentSimple.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/AssignmentSimple.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/CompoundStatement.java](src/org/benf/cfr/reader/bytecode/analysis/parse/statement/CompoundStatement.java)
- [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java](src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java)
- [src/org/benf/cfr/reader/bytecode/analysis/variables/Ident.java](src/org/benf/cfr/reader/bytecode/analysis/variables/Ident.java)
- [src/org/benf/cfr/reader/bytecode/analysis/variables/VariableFactory.java](src/org/benf/cfr/reader/bytecode/analysis/variables/VariableFactory.java)

</details>



## Purpose and Scope

This document describes CFR's expression representation system, which models all Java expressions encountered during decompilation. The expression system includes LValues (assignable locations like variables and fields), literals, type casting, constructor invocations, and a pattern matching framework for expression rewriting and transformation.

For information about how expressions flow through the decompilation pipeline, see [Bytecode Analysis Pipeline](#4). For details on type inference and resolution, see [Type System](#6). For structured statement representation that contains these expressions, see [Structured Statement System](#11).

## Expression Representation Overview

CFR represents expressions through a hierarchy of classes implementing the `Expression` interface. Each expression carries type information through `InferredJavaType` and supports various transformation operations including cloning, rewriting, and precedence-based dumping.

### Core Expression Abstractions

```mermaid
graph TB
    subgraph "Expression Core"
        Expression["Expression Interface<br/>bytecode/analysis/parse/Expression"]
        AbstractExpression["AbstractExpression<br/>Base Implementation"]
        LValue["LValue Interface<br/>Assignable Locations"]
        AbstractLValue["AbstractLValue<br/>Base LValue"]
    end
    
    subgraph "Expression Categories"
        Literal["Literal<br/>Constants"]
        TypedLiteral["TypedLiteral<br/>Typed Constants"]
        Cast["CastExpression<br/>Type Casts"]
        Arithmetic["ArithmeticOperation<br/>Binary Ops"]
        Function["Function Invocations<br/>Member/Static/Super"]
        Constructor["Constructor Invocations<br/>Simple/Anonymous"]
        Ternary["TernaryExpression<br/>Conditional ?:"]
    end
    
    subgraph "LValue Implementations"
        LocalVar["LocalVariable<br/>Method Parameters/Locals"]
        FieldVar["FieldVariable<br/>Instance Fields"]
        StaticVar["StaticVariable<br/>Static Fields"]
        StackLabel["StackSSALabel<br/>SSA Stack Values"]
        ArrayVar["ArrayVariable<br/>Array Elements"]
    end
    
    Expression --> AbstractExpression
    AbstractExpression --> Literal
    AbstractExpression --> Cast
    AbstractExpression --> Arithmetic
    AbstractExpression --> Function
    AbstractExpression --> Constructor
    AbstractExpression --> Ternary
    
    Expression --> LValue
    LValue --> AbstractLValue
    AbstractLValue --> LocalVar
    AbstractLValue --> FieldVar
    AbstractLValue --> StaticVar
    AbstractLValue --> StackLabel
    AbstractLValue --> ArrayVar
    
    Literal -.contains.-> TypedLiteral
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/Expression.java:1-50](), [src/org/benf/cfr/reader/bytecode/analysis/parse/LValue.java:1-70](), [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/AbstractExpression.java:21-147](), [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/AbstractLValue.java:1-50]()

### Expression Capabilities

All expressions in CFR support a standardized set of operations defined in the `Expression` interface:

| Operation | Purpose | Return Type |
|-----------|---------|-------------|
| `getInferredJavaType()` | Get type information | `InferredJavaType` |
| `dump(Dumper)` | Generate Java source code | `Dumper` |
| `deepClone(CloneHelper)` | Create independent copy | `Expression` |
| `replaceSingleUsageLValues(...)` | Inline single-use variables | `Expression` |
| `applyExpressionRewriter(...)` | Apply transformation pass | `Expression` |
| `collectTypeUsages(...)` | Track type references | `void` |
| `collectUsedLValues(...)` | Track variable usage | `void` |
| `getPrecedence()` | Get operator precedence | `Precedence` |
| `canThrow(ExceptionCheck)` | Check if can throw exception | `boolean` |

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/Expression.java:1-50](), [src/org/benf/cfr/reader/bytecode/analysis/parse/expression/AbstractExpression.java:31-110]()

## LValues: Assignable Locations

LValues represent locations that can be assigned to in Java code. CFR models five distinct categories of LValues, each with specialized behavior.

### LValue Interface Contract

```mermaid
graph LR
    subgraph "LValue Contract"
        LValue["LValue Interface"]
        
        Ops["Core Operations"]
        Assignment["Assignment Tracking"]
        SSA["SSA Support"]
        Mutation["Mutation Analysis"]
    end
    
    LValue --> Ops
    LValue --> Assignment
    LValue --> SSA
    LValue --> Mutation
    
    Ops --> |"getNumberOfCreators()"| CreatorCount["Track Definition Count"]
    Assignment --> |"collectLValueAssignments(...)"| Collector["Collect All Assignments"]
    SSA --> |"collectVariableMutation(...)"| SSAIds["Generate SSA Identifiers"]
    Mutation --> |"replaceSingleUsageLValues(...)"| Inline["Enable Inlining"]
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/LValue.java:15-69]()

### LValue Implementation Types

| LValue Type | Class | Purpose | Characteristics |
|-------------|-------|---------|-----------------|
| **Local Variable** | `LocalVariable` | Method parameters and local variables | Has `NamedVariable`, stack index, `Ident` [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/LocalVariable.java:21-40]() |
| **Field Variable** | `FieldVariable` | Instance field access (object.field) | Contains object expression, field metadata [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/FieldVariable.java:26-38]() |
| **Static Variable** | `StaticVariable` | Static field access (Class.field) | Class-qualified, supports simple/FQN forms [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StaticVariable.java:19-57]() |
| **Stack SSA Label** | `StackSSALabel` | SSA form stack values | Unique ID, tracks source/usage count [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/StackSSALabel.java:16-25]() |
| **Array Variable** | `ArrayVariable` | Array element access (array[index]) | Wraps `ArrayIndex` expression [src/org/benf/cfr/reader/bytecode/analysis/parse/lvalue/ArrayVariable.java:15-30]() |

For detailed information about each LValue type, see [LValues and Variables](#8.1).

## Typed Literals

CFR represents constant values through the `TypedLiteral` class, which combines a literal value with its inferred Java type. This enables proper rendering of numeric literals (hex vs decimal), character literals, and special handling for boolean values.

### Literal Rendering Strategy

CFR uses context-aware rendering for literals based on type and value:

- **Integers**: Rendered as decimal, hex (0x...), boolean (true/false), or char ('x').
- **Boolean Inference**: Integer 0/1 literals initially guessed as boolean, promoted to int if used in arithmetic.
- **Boolean Edge Case**: Non-0/1 values render as "X != 0" to preserve abnormal values.

For details on literal construction and type casting, see [Literals and Type Casting](#8.2).

## Cast Expressions

The `CastExpression` class represents explicit type casts in Java code. CFR distinguishes between implicit casts (which can be omitted) and forced casts (which must be rendered).

### Cast Expression Lifecycle

Cast expressions undergo transformation through multiple pipeline stages:

1. **Creation**: Casts created for all type conversions, including implicit ones.
2. **Boxing Rewriting**: `PrimitiveBoxingRewriter` removes redundant casts during boxing/unboxing [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/PrimitiveBoxingRewriter.java:156-203]().
3. **Implicit Removal**: Casts that can be inferred from context are stripped.
4. **Forced Preservation**: Casts marked as `forced` are always rendered.

For details on cast handling, see [Literals and Type Casting](#8.2).

## Boxing and Unboxing

CFR handles primitive boxing (int → Integer) and unboxing (Integer → int) through the `PrimitiveBoxingRewriter`, which operates during the Op04 stage to "sugar" boxing operations into implicit conversions.

### Boxing/Unboxing Recognition

```mermaid
graph TB
    subgraph "Boxing Pattern Recognition"
        PBR["PrimitiveBoxingRewriter<br/>op4rewriters/PrimitiveBoxingRewriter"]
        
        Boxing["Boxing Detection<br/>Integer.valueOf(int)"]
        Unboxing["Unboxing Detection<br/>intValue()"]
    end
    
    subgraph "Context-Aware Removal"
        Param["sugarParameterBoxing()<br/>Function Arguments"]
        NonParam["sugarNonParameterBoxing()<br/>Other Contexts"]
    end
    
    PBR --> Boxing
    PBR --> Unboxing
    
    Boxing --> Param
    Unboxing --> NonParam
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/opgraph/op4rewriters/PrimitiveBoxingRewriter.java:1-120]()

## Pattern Matching System

CFR uses a sophisticated wildcard-based pattern matching system for expression rewriting. The `WildcardMatch` class acts as a factory and state container for wildcard patterns that can match and capture expressions, LValues, and other code constructs.

### Wildcard Architecture

```mermaid
graph TB
    subgraph "WildcardMatch Factory"
        WM["WildcardMatch<br/>parse/wildcard/WildcardMatch"]
        
        State["Captured State<br/>Maps: name → matched value"]
    end
    
    subgraph "Wildcard Types"
        Expr["ExpressionWildcard"]
        LVal["LValueWildcard"]
        Stack["StackLabelWildcard"]
        MemberFn["MemberFunctionInvokationWildcard"]
        StaticFn["StaticFunctionInvokationWildcard"]
        Ctor["ConstructorInvokationSimpleWildcard"]
    end
    
    WM --> State
    WM -.creates.-> Expr
    WM -.creates.-> LVal
    WM -.creates.-> Stack
    WM -.creates.-> MemberFn
    WM -.creates.-> StaticFn
    WM -.creates.-> Ctor
```

**Sources:** [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:37-150]()

### Wildcard Pattern Matching Lifecycle

Each wildcard type implements matching logic where:

1. **First Match**: Wildcard captures the value and returns true.
2. **Subsequent Matches**: Wildcard compares against captured value.
3. **Reset**: `WildcardMatch.reset()` clears all captured values for reuse [src/org/benf/cfr/reader/bytecode/analysis/parse/wildcard/WildcardMatch.java:65-82]().

For detailed information about the pattern matching system, see [Pattern Matching System](#8.4).

## Related Systems

- **Type System** ([Type System](#6)): Provides `InferredJavaType` and `JavaTypeInstance` used by all expressions.
- **Bytecode Analysis Pipeline** ([Bytecode Analysis Pipeline](#4)): Expressions are created and transformed through Op01-Op04 stages.
- **Structured Statement System** ([Structured Statement System](#11)): Expressions are embedded in structured statements like `StructuredAssignment` [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/AssignmentSimple.java:27]().
- **Constructor Invocations** ([Constructor Invocations](#8.3)): Specialized handling for object creation and anonymous inner classes via `CreationCollector` [src/org/benf/cfr/reader/bytecode/analysis/parse/statement/AssignmentSimple.java:75-77]().

---

