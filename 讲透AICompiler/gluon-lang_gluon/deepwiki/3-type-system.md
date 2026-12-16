<!-- source: DeepWiki mcp.deepwiki.com · repo gluon-lang/gluon · page 3 Type System · fetched 2026-11-17 -->

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [base/src/lib.rs](base/src/lib.rs)
- [base/src/resolve.rs](base/src/resolve.rs)
- [base/src/types/mod.rs](base/src/types/mod.rs)
- [base/tests/types.rs](base/tests/types.rs)
- [c-api/src/lib.rs](c-api/src/lib.rs)
- [check/src/kindcheck.rs](check/src/kindcheck.rs)
- [check/src/lib.rs](check/src/lib.rs)
- [check/src/substitution.rs](check/src/substitution.rs)
- [check/src/typecheck.rs](check/src/typecheck.rs)
- [check/src/unify.rs](check/src/unify.rs)
- [check/src/unify_type.rs](check/src/unify_type.rs)

</details>



The Gluon Type System provides static type checking with full type inference based on the Hindley-Milner type system with several modern extensions. This page explains the internal representation and implementation of Gluon's type system, how typechecking works, and how the various components interact to provide a powerful and expressive type system with minimal type annotations.

For information about using the type system in Gluon programs, see [Gluon Overview](#1).

## Core Type Representation

Types in Gluon are represented by the `Type` enum defined in `base/src/types/mod.rs`. The type system uses reference-counted pointers (`ArcType` and `RcType`) to efficiently share types without deep copying during typechecking.

```mermaid
classDiagram
    class Type {
        <<enum>>
        +Hole
        +Opaque
        +Error
        +Builtin(BuiltinType)
        +Forall(Generics, T)
        +App(T, Types)
        +Function(ArgType, T, T)
        +Record(T)
        +Variant(T)
        +Effect(T)
        +Alias(AliasRef~Id, T~)
        +Variable(TypeVariable)
        +Generic(Generic)
        +Ident(KindedIdent)
        +ExtendRow
        +EmptyRow
    }
    
    class TypeVariable {
        +kind: ArcKind
        +id: u32
    }
    
    class Generic {
        +id: Id
        +kind: ArcKind
    }
    
    class ArcType {
        +typ: Arc~Type~
        +flags: Flags
    }
    
    class AliasRef {
        +index: usize
        +group: Arc~[AliasData]~
        +typ() : Cow~T~
    }
    
    class AliasData {
        +name: Id
        +args: T::Generics
        +typ: T
        +is_implicit: bool
    }
    
    class Field {
        +name: FieldId
        +typ: T
    }
    
    Type --> TypeVariable
    Type --> Generic
    Type --> AliasRef
    ArcType --> Type
    AliasRef --> AliasData
    Type ..> Field : uses
```

Sources: [base/src/types/mod.rs:245-310](base/src/types/mod.rs:245-310), [base/src/types/mod.rs:309-811](base/src/types/mod.rs:309-811)

### Key Type Constructors

The type system supports several important type constructors:

- **Functions**: `Type::Function(ArgType, T, T)` - Represents function types (e.g., `Int -> String`)
- **Records**: `Type::Record(T)` - Represents record types (e.g., `{x: Int, y: String}`)
- **Variants**: `Type::Variant(T)` - Represents algebraic data types (e.g., `| None | Some a`)
- **Type Applications**: `Type::App(T, Types)` - Represents type constructor applications (e.g., `List Int`)
- **Polymorphic Types**: `Type::Forall(Generics, T)` - Represents universal quantification (e.g., `forall a. a -> a`)
- **Type Aliases**: `Type::Alias(AliasRef)` - Represents named type aliases

Each type carries `Flags` that indicate properties such as whether it contains variables or forall quantifiers, which optimizes various algorithms during typechecking.

Sources: [base/src/types/mod.rs:91-124](base/src/types/mod.rs:91-124), [base/src/types/mod.rs:245-310](base/src/types/mod.rs:245-310)

## Type System Architecture

The type system is implemented across several interrelated components that work together during typechecking:

```mermaid
graph TD
    classDef primaryComponent fill:#f9f9f9,stroke:#333,stroke-width:2px

    TypeRepresentation["Type Representation<br>(base/src/types/mod.rs)"]:::primaryComponent
    
    TypeCheck["Type Checker<br>(check/src/typecheck.rs)"]:::primaryComponent
    
    KindCheck["Kind Checker<br>(check/src/kindcheck.rs)"]:::primaryComponent
    
    Unify["Unification<br>(check/src/unify.rs)"]:::primaryComponent
    
    UnifyType["Type Unification<br>(check/src/unify_type.rs)"]:::primaryComponent
    
    Substitution["Substitution<br>(check/src/substitution.rs)"]:::primaryComponent
    
    AliasResolver["Alias Resolution<br>(base/src/resolve.rs)"]
    
    ImplicitResolver["Implicit Resolution<br>(check/src/implicits.rs)"]
    
    TypeRepresentation --> TypeCheck
    TypeRepresentation --> KindCheck
    TypeRepresentation --> UnifyType
    
    KindCheck --> TypeCheck
    Unify --> TypeCheck
    UnifyType --> TypeCheck
    Unify --> UnifyType
    Substitution --> Unify
    Substitution --> UnifyType
    Substitution --> TypeCheck
    AliasResolver --> TypeCheck
    ImplicitResolver --> TypeCheck
```

Sources: [check/src/lib.rs:20-37](check/src/lib.rs:20-37)

### Type Checker

The `Typecheck` struct in `check/src/typecheck.rs` is the main component responsible for inferring and checking types of expressions. It maintains:

- An environment of variables in scope and their types
- A substitution mapping type variables to their inferred types
- An implicit resolver for handling implicit parameters
- Error tracking for reporting type errors

Sources: [check/src/typecheck.rs:128-141](check/src/typecheck.rs:128-141)

### Kind Checker

The `KindCheck` struct in `check/src/kindcheck.rs` ensures that types are well-formed by verifying that type constructors are applied to the correct number and kinds of arguments. Kinds are essentially "types of types":

- `Type`: The kind of concrete types like `Int` or `String`
- `Row`: The kind of record and variant rows
- `Type -> Type`: The kind of type constructors like `List`
- `Type -> Type -> Type`: The kind of type constructors like `Map`

Sources: [check/src/kindcheck.rs:26-39](check/src/kindcheck.rs:26-39)

### Unification

The unification system (`check/src/unify.rs` and `check/src/unify_type.rs`) is responsible for finding type substitutions that make two types equal. Unification is the core of Hindley-Milner type inference.

Unification handles:
- Variable unification with non-variable types
- Structural unification of compound types
- Handling of type aliases
- Occurs check to prevent infinite types

Sources: [check/src/unify.rs:91-127](check/src/unify.rs:91-127), [check/src/unify_type.rs:310-438](check/src/unify_type.rs:310-438)

### Substitution

The `Substitution` struct in `check/src/substitution.rs` maintains the mappings between type variables and their inferred types. It uses a union-find data structure for efficient variable lookups and updates during unification.

Sources: [check/src/substitution.rs:30-47](check/src/substitution.rs:30-47)

## Typechecking Process

The typechecking process in Gluon follows these high-level steps:

```mermaid
sequenceDiagram
    participant AST as "AST Expression"
    participant TC as "Typecheck"
    participant KC as "KindCheck"
    participant UT as "UnifyType"
    participant Sub as "Substitution"
    participant IR as "ImplicitResolver"
    
    AST->>TC: typecheck_expr_expected
    TC->>TC: Clear environment
    TC->>TC: Check for recursion
    
    alt Has expected type
        TC->>TC: Create unifiable signature
        TC->>TC: Skolemize existentials
    end
    
    TC->>TC: typecheck_bindings
    
    loop For each subexpression
        TC->>TC: typecheck_opt
        
        alt Expression type
            TC->>TC: find (for identifiers)
            TC->>TC: instantiate_sigma (for polymorphic types)
            
            TC->>KC: kindcheck (for type annotations)
            KC->>UT: unify kinds
            KC-->>TC: kind result
            
            TC->>UT: unify types
            UT->>Sub: update substitution
            UT-->>TC: unified type
        end
    end
    
    TC->>IR: resolve implicits
    TC->>TC: generalize_type
    TC->>Sub: apply substitution
    
    TC-->>AST: Annotated AST with types
```

Sources: [check/src/typecheck.rs:470-597](check/src/typecheck.rs:470-597)

### Type Inference

The main entry point for type inference is `typecheck_expr_expected` in `Typecheck`, which:

1. Translates any expected type
2. Clears the environment stack
3. Checks for recursion issues
4. Creates unifiable signatures if needed
5. Typechecks bindings and expressions
6. Resolves implicit parameters
7. Generalizes the inferred type
8. Applies the final substitution to get concrete types

Sources: [check/src/typecheck.rs:477-486](check/src/typecheck.rs:477-486), [check/src/typecheck.rs:488-597](check/src/typecheck.rs:488-597)

### Type Unification

The unification process determines if two types can be made equal through substitution of type variables. The core unification algorithm:

1. If either type is a variable, update the substitution to unify them
2. For compound types (functions, records, etc.), recursively unify their components
3. If the types don't match structurally, report a type error

Sources: [check/src/unify_type.rs:382-706](check/src/unify_type.rs:382-706)

## Advanced Type Features

### Polymorphic Records and Row Types

Gluon supports row polymorphism, allowing functions to work with records that have at least the required fields, but possibly more:

```
// A record type with an x field and potentially more fields
{ x : Int | r }
```

This is implemented using extension rows (`Type::ExtendRow`) and row variables. Records are unified by matching their fields and ensuring any required fields are present.

Sources: [check/src/unify_type.rs:470-566](check/src/unify_type.rs:470-566)

### Algebraic Data Types (Variants)

Variants are implemented similar to records but represent sum types:

```
// Option type with None and Some constructors
| None | Some a
```

Internally, this uses the `Type::Variant` constructor with an extension row containing the variant constructors.

Sources: [base/src/types/mod.rs:197-204](base/src/types/mod.rs:197-204)

### Type Aliases

Type aliases are represented using the `Alias`, `AliasRef`, and `AliasData` types. The alias resolution system handles expanding aliases and prevents infinite recursion during unification.

```
// StringMap is an alias for Map String
type StringMap a = Map String a
```

Sources: [base/src/resolve.rs:17-22](base/src/resolve.rs:17-22), [base/src/types/mod.rs:371-441](base/src/types/mod.rs:371-441)

### Implicit Parameters

Gluon supports implicit parameters which are automatically passed based on their type. The `ImplicitResolver` handles finding and resolving these parameters during typechecking.

Sources: [check/src/typecheck.rs:136-137](check/src/typecheck.rs:136-137)

## Type System Components in Detail

```mermaid
classDiagram
    class Typecheck {
        -environment: Environment
        -symbols: SymbolModule
        -subs: Substitution~RcType~
        -named_variables: FnvMap
        -errors: Errors
        -implicit_resolver: ImplicitResolver
        +typecheck_expr(expr) : ArcType
        +typecheck_expr_expected(expr, type) : ArcType
        -typecheck_bindings(bindings) : ModType
        -infer_expr(expr) : ModType
        -typecheck(expr, expected) : ModType
    }
    
    class KindCheck {
        -variables: ScopedMap
        -errors: Errors
        -info: TypeEnv
        -subs: Substitution~ArcKind~
        -kind_cache: KindCache
        +kindcheck_type(typ) : ArcKind
        +kindcheck_expected(typ, expected) : ArcKind
        -kindcheck(typ) : ArcKind
        -unify(expected, actual) : ArcKind
    }
    
    class Substitution {
        -union: UnificationTable
        -variables: FixedVec~T~
        -types: FixedVecMap~T~
        +new_var() : T
        +union(variable, typ) : Result
        +real(typ) : T
        +make_real(typ)
        +zonk(typ) : T
    }
    
    class Environment {
        -environment: TypecheckEnv
        -stack: ScopedMap
        -stack_types: ScopedMap
        -kind_cache: KindCache
        -type_variables: ScopedMap
        +find_type(id) : RcType
        +find_type_info(id) : Alias
    }
    
    class ImplicitResolver {
        -implicit_bindings: ImplicitBindings
        -scopes: Vec~usize~
        -stack_variables: ScopedMap
        +resolve(expr)
        +on_stack_var(id, typ)
        +enter_scope()
        +exit_scope()
    }
    
    Typecheck --> Environment
    Typecheck --> Substitution
    Typecheck --> ImplicitResolver
    KindCheck --> Substitution
```

Sources: [check/src/typecheck.rs:62-116](check/src/typecheck.rs:62-116), [check/src/kindcheck.rs:26-39](check/src/kindcheck.rs:26-39), [check/src/substitution.rs:30-47](check/src/substitution.rs:30-47)

## Type System Integration with VM

The typechecked expressions with their inferred types are passed to the Core compiler which converts them to bytecode for execution by the VM:

```mermaid
graph TB
    classDef importantComponent fill:#f9f9f9,stroke:#333,stroke-width:2px
    
    Parser["Parser<br>(AST Creation)"]
    
    TypeCheck["Type Checker<br>(Type Inference)"]:::importantComponent
    
    CoreExpr["Core Expression<br>(Translation)"]
    
    Optimize["Optimizer"]
    
    Compiler["Bytecode Compiler"]
    
    VM["Virtual Machine<br>(Execution)"]
    
    Parser --> TypeCheck
    TypeCheck --> CoreExpr
    CoreExpr --> Optimize
    Optimize --> Compiler
    Compiler --> VM
```

Sources: [c-api/src/lib.rs:41-47](c-api/src/lib.rs:41-47)

## Summary

Gluon's type system provides a robust foundation for static typing with powerful features:

1. Full type inference based on Hindley-Milner algorithm
2. Polymorphic types with universal quantification
3. Row polymorphism for records and variants
4. Higher-kinded types and kind checking
5. Type aliases with proper resolution
6. Implicit parameter resolution

The implementation uses reference-counted types and efficient data structures like union-find to ensure good performance during typechecking while providing detailed type error messages.

Sources: [check/src/typecheck.rs:1-4](check/src/typecheck.rs:1-4), [check/src/lib.rs:2-5](check/src/lib.rs:2-5)

---

