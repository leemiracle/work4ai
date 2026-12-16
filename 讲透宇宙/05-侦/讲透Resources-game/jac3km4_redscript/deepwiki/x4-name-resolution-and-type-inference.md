<!-- source: DeepWiki mcp.deepwiki.com · repo jac3km4/redscript · extra page Name Resolution and Type Inference · fetched 2026-11-16 -->

# Name Resolution and Type Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/compiler/frontend/src/lower.rs](crates/compiler/frontend/src/lower.rs)
- [crates/compiler/frontend/src/lower/error.rs](crates/compiler/frontend/src/lower/error.rs)
- [crates/compiler/frontend/src/lower/types.rs](crates/compiler/frontend/src/lower/types.rs)
- [crates/compiler/frontend/src/stages/infer.rs](crates/compiler/frontend/src/stages/infer.rs)
- [crates/compiler/frontend/src/stages/resolution.rs](crates/compiler/frontend/src/stages/resolution.rs)
- [crates/syntax/parser/src/lexer.rs](crates/syntax/parser/src/lexer.rs)

</details>



This document covers the semantic analysis phase of the REDscript compiler frontend, specifically the name resolution and type inference processes. This stage transforms the parsed AST into a semantically analyzed representation where all identifiers are resolved to their definitions and all expressions have inferred types.

For information about the parsing and AST construction that precedes this stage, see [Parsing and AST](#4.2.1). For details about the symbol table management that supports this process, see [Symbol Management](#4.2.2). For the subsequent IR generation phase, see [Lowering to IR](#4.2.4).

## Overview

The name resolution and type inference stage consists of two main phases:

1. **Name Resolution**: Resolves all identifiers (types, functions, variables) to their definitions and builds comprehensive symbol tables
2. **Type Inference**: Infers types for all expressions, performs type checking, and solves type constraints using a polymorphic type system

## Name Resolution Process

The name resolution process is handled by the `NameResolution` struct, which processes modules in dependency order and builds symbol tables for all program entities.

### Module Processing Pipeline

```mermaid
flowchart TD
    SourceModules["Source Modules"] --> NameResolution["NameResolution::new()"]
    NameResolution --> ProcessModules["Process Each Module"]
    
    ProcessModules --> ParseItems["Parse Item Declarations"]
    ParseItems --> ProcessConditionals["process_conditionals()"]
    ProcessConditionals --> CreateStubs["Create Type Stubs"]
    
    CreateStubs --> ProcessImports["Process Import Statements"]
    ProcessImports --> ProcessAggregates["process_aggregate()"]
    ProcessAggregates --> ProcessEnums["process_enum()"]
    ProcessEnums --> ProcessFreeFunctions["process_free_function()"]
    ProcessFreeFunctions --> ProcessFreeFields["process_free_field()"]
    
    ProcessFreeFields --> TypeInference["TypeInference Stage"]
    
    subgraph "Symbol Table Population"
        CreateStubs --> ModuleMap["ModuleMap"]
        ProcessAggregates --> Symbols["Symbols<'ctx>"]
        ProcessEnums --> Symbols
        ProcessFreeFunctions --> Symbols
    end
```

**Sources**: [crates/compiler/frontend/src/stages/resolution.rs:54-385]()

### Type Resolution and Annotation Processing

The name resolution stage handles various type constructs and annotations:

| Entity Type | Processing Function | Key Responsibilities |
|-------------|-------------------|---------------------|
| Classes/Structs | `process_aggregate()` | Type parameters, inheritance, method/field resolution |
| Enums | `process_enum()` | Variant name and value validation |
| Free Functions | `process_free_function()` | Annotation processing (`@intrinsic`, `@wrapMethod`, etc.) |
| Methods | Method processing within aggregates | Visibility, overriding, static/instance resolution |

**Sources**: [crates/compiler/frontend/src/stages/resolution.rs:387-653]()

### Import and Export Resolution

```mermaid
flowchart LR
    ModuleA["Module A"] --> ImportStmt["import Module.B.*"]
    ImportStmt --> ModuleMap["ModuleMap::visit_import()"]
    ModuleMap --> TypeScope["TypeScope"]
    ModuleMap --> FuncScope["FuncScope"]
    
    ModuleB["Module B"] --> ExportTypes["Export::Type"]
    ModuleB --> ExportFunctions["Export::FreeFunction"]
    
    ExportTypes --> TypeScope
    ExportFunctions --> FuncScope
    
    TypeScope --> LocalResolver["Local Type Resolution"]
    FuncScope --> LocalResolver
```

**Sources**: [crates/compiler/frontend/src/stages/resolution.rs:320-337]()

## Type Inference System

The type inference system uses a sophisticated polymorphic type system with constraint-based solving. The core of this system is the `PolyType` enum and associated constraint solver.

### Polymorphic Type System

```mermaid
classDiagram
    class PolyType {
        +Mono(InferredType)
        +Var(Var)
        +fresh() PolyType
        +coalesce() Type
        +constrain() Result
        +lub() Result
        +glb() Result
    }
    
    class InferredType {
        +Nothing
        +Data(InferredTypeApp)
        +Ctx(InferredCtxVar)
        +constrain() Result
        +is_subtype_compatible() bool
    }
    
    class Var {
        +lower InferredType
        +upper Option~InferredType~
        +add_upper() Result
        +add_lower() Result
        +unify() Result
    }
    
    PolyType --> InferredType
    PolyType --> Var
    InferredType --> InferredTypeApp
```

**Sources**: [crates/compiler/frontend/src/lower/types.rs:264-466]()

### Type Constraint Solving

The constraint solver operates through unification and bounds propagation:

```mermaid
flowchart TD
    TypeVar["Type Variable α"] --> AddLower["add_lower(τ₁)"]
    TypeVar --> AddUpper["add_upper(τ₂)"]
    
    AddLower --> LowerBound["α ⊇ τ₁"]
    AddUpper --> UpperBound["α ⊆ τ₂"]
    
    LowerBound --> Unify["unify(α, β)"]
    UpperBound --> Unify
    
    Unify --> ConstraintCheck["τ₁ ⊆ τ₂"]
    ConstraintCheck --> Success["Unified Variable"]
    ConstraintCheck --> TypeError["TypeError::Mismatch"]
    
    subgraph "Constraint Operations"
        Constrain["constrain(α, β)"]
        LUB["lub(α, β)"]
        GLB["glb(α, β)"]
    end
    
    Constrain --> Unify
    LUB --> AddLower
    GLB --> AddUpper
```

**Sources**: [crates/compiler/frontend/src/lower/types.rs:375-425](), [crates/compiler/frontend/src/lower/types.rs:571-584]()

### Expression Type Inference

The `Lower` struct handles expression-level type inference during the lowering process:

```mermaid
flowchart TD
    Expression["AST Expression"] --> LowerExpr["Lower::lower_expr_with()"]
    LowerExpr --> TypeHint["Type Hint (Optional)"]
    LowerExpr --> ExpressionType["Expression Type Check"]
    
    ExpressionType --> LiteralTypes["Literal Type Inference"]
    ExpressionType --> CallResolution["Function Call Resolution"]
    ExpressionType --> MemberAccess["Member Access Resolution"]
    ExpressionType --> ArrayLiterals["Array Literal Inference"]
    
    CallResolution --> OverloadResolution["Overload Resolution"]
    OverloadResolution --> TypeArgInference["Type Argument Inference"]
    
    MemberAccess --> FieldResolution["Field Resolution"]
    MemberAccess --> MethodResolution["Method Resolution"]
    
    TypeArgInference --> Coercion["Type Coercion"]
    FieldResolution --> Coercion
    MethodResolution --> Coercion
    LiteralTypes --> Coercion
    ArrayLiterals --> Coercion
    
    Coercion --> FinalType["Final Inferred Type"]
```

**Sources**: [crates/compiler/frontend/src/lower.rs:617-926]()

## Type Coercion System

The compiler supports several types of automatic coercion between compatible types:

| Coercion Type | Description | Implementation |
|---------------|-------------|----------------|
| Reference Coercion | `T` ↔ `ref<T>` | `Coercion::FromRef`, `Coercion::IntoRef` |
| Variant Boxing | `T` → `Variant` | `Coercion::IntoVariant` |
| Subtype Coercion | `SubType` → `SuperType` | Direct constraint satisfaction |

```mermaid
flowchart LR
    InputType["Input Type τ₁"] --> CoerceCheck["PolyType::coerce()"]
    TargetType["Target Type τ₂"] --> CoerceCheck
    
    CoerceCheck --> RefCoercion["Reference Coercion Check"]
    CoerceCheck --> VariantCoercion["Variant Coercion Check"]
    CoerceCheck --> DirectConstraint["Direct Constraint"]
    
    RefCoercion --> StripRef["strip_ref()"]
    VariantCoercion --> VariantCheck["target == Variant"]
    DirectConstraint --> ConstrainResult["constrain(τ₁, τ₂)"]
    
    StripRef --> CoercionKind["Some(Coercion)"]
    VariantCheck --> CoercionKind
    ConstrainResult --> NoCoercion["None"]
    ConstrainResult --> TypeError["TypeError"]
```

**Sources**: [crates/compiler/frontend/src/lower/types.rs:400-424]()

## Error Handling and Diagnostics

The type inference system provides detailed error reporting through the `Error` and `TypeError` enums:

### Error Categories

| Error Type | Code | Description |
|------------|------|-------------|
| `UnresolvedVar` | `UNRESOLVED_REF` | Identifier not found in scope |
| `UnresolvedType` | `UNRESOLVED_TYPE` | Type name not found |
| `UnresolvedMember` | `UNRESOLVED_MEMBER` | Member not found on type |
| `TypeError` | `TYPE_ERR` | Type constraint violation |
| `MultipleMatchingOverloads` | `MULTIPLE_MATCHING_OVERLOADS` | Ambiguous function call |

```mermaid
flowchart TD
    TypeError["TypeError<'ctx>"] --> Mismatch["Mismatch(found, expected)"]
    TypeError --> Incompatible["Incompatible(lhs, rhs)"]
    TypeError --> CannotUnify["CannotUnify(lhs, rhs)"]
    TypeError --> Nested["Nested(inner, lhs, rhs)"]
    
    LowerError["Error<'ctx>"] --> TypeWrapper["Type(TypeError, Span)"]
    LowerError --> UnresolvedVar["UnresolvedVar(name, span)"]
    LowerError --> UnresolvedType["UnresolvedType(name, span)"]
    LowerError --> UnresolvedMember["UnresolvedMember(type, member, span)"]
    
    TypeWrapper --> TypeError
    
    subgraph "Error Reporting"
        LowerReporter["LowerReporter"]
        DiagnosticLevel["DiagnosticLevel"]
        ErrorCode["Error Code"]
    end
    
    LowerError --> LowerReporter
    LowerError --> DiagnosticLevel
    LowerError --> ErrorCode
```

**Sources**: [crates/compiler/frontend/src/lower/error.rs:17-192]()

## Integration Points

### Input from Symbol Management

The name resolution stage receives initial symbol tables from the symbol management system and populates them with resolved entities:

- Type definitions from parsed aggregates and enums
- Function signatures from parsed function declarations  
- Import/export mappings from module dependencies

### Output to IR Lowering

The type inference stage produces fully typed AST nodes that are consumed by the IR lowering stage:

- All identifiers resolved to specific symbol table entries
- All expressions annotated with inferred types
- Type constraints satisfied and polymorphic types monomorphized where possible

**Sources**: [crates/compiler/frontend/src/stages/infer.rs:31-212]()

## Key Algorithms

### Hindley-Milner Style Inference

The system implements a constraint-based type inference algorithm similar to Hindley-Milner:

1. Generate fresh type variables for unknown types
2. Collect constraints from expression context
3. Solve constraints through unification
4. Instantiate polymorphic types as needed

### Occurs Check

The unification algorithm includes an occurs check to prevent infinite types, though the current implementation has TODO comments indicating this needs completion.

**Sources**: [crates/compiler/frontend/src/lower/types.rs:527-584]()

---

