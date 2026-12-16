<!-- source: DeepWiki mcp.deepwiki.com · repo exaloop/codon · extra page Type Inference and Unification · fetched 2026-11-17 -->

# Type Inference and Unification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [codon/parser/ast/types/class.cpp](codon/parser/ast/types/class.cpp)
- [codon/parser/ast/types/class.h](codon/parser/ast/types/class.h)
- [codon/parser/ast/types/function.cpp](codon/parser/ast/types/function.cpp)
- [codon/parser/ast/types/function.h](codon/parser/ast/types/function.h)
- [codon/parser/ast/types/link.cpp](codon/parser/ast/types/link.cpp)
- [codon/parser/ast/types/link.h](codon/parser/ast/types/link.h)
- [codon/parser/ast/types/type.h](codon/parser/ast/types/type.h)
- [codon/parser/cache.cpp](codon/parser/cache.cpp)
- [codon/parser/cache.h](codon/parser/cache.h)
- [codon/parser/visitors/translate/translate.cpp](codon/parser/visitors/translate/translate.cpp)
- [codon/parser/visitors/typecheck/access.cpp](codon/parser/visitors/typecheck/access.cpp)
- [codon/parser/visitors/typecheck/call.cpp](codon/parser/visitors/typecheck/call.cpp)
- [codon/parser/visitors/typecheck/function.cpp](codon/parser/visitors/typecheck/function.cpp)
- [codon/parser/visitors/typecheck/infer.cpp](codon/parser/visitors/typecheck/infer.cpp)
- [codon/parser/visitors/typecheck/typecheck.cpp](codon/parser/visitors/typecheck/typecheck.cpp)
- [codon/parser/visitors/typecheck/typecheck.h](codon/parser/visitors/typecheck/typecheck.h)
- [stdlib/internal/core.codon](stdlib/internal/core.codon)
- [stdlib/internal/internal.codon](stdlib/internal/internal.codon)

</details>



## Purpose and Scope

This document describes the type inference and unification system in the Codon compiler, which implements a Hindley-Milner style Algorithm W for automatic type deduction. The inference engine operates on the type representation structures described in [Type Representation](#4.3.1), transforming unbound type variables into concrete or generic types through iterative unification and realization.

The type checker in [Type Checking](#4.4) uses these inference mechanisms to validate and transform the typed AST. For details on how types are represented internally, see [Type Representation](#4.3.1).

---

## Type Inference Algorithm Overview

Codon implements a variant of Algorithm W (Hindley-Milner type inference) with support for explicit type annotations, generics, static types, and traits. The algorithm operates through iterative transformation passes that progressively refine type information until all types are either resolved or determined to be unresolvable.

### Core Inference Loop

The main type inference entry point is `TypecheckVisitor::inferTypes()`, which iterates until either the statement is fully typed or no progress is made:

```mermaid
flowchart TD
    Start["inferTypes(stmt)"] --> Init["iteration = 1<br/>changedNodes = 0"]
    Init --> Check{iteration >= MAX_TYPECHECK_ITER?}
    Check -->|Yes| Error["Throw ParserException<br/>'cannot typecheck in reasonable time'"]
    Check -->|No| Transform["TypecheckVisitor::transform(stmt)<br/>Visit and transform AST nodes"]
    Transform --> Progress{changedNodes > 0?}
    Progress -->|No| CheckDone{stmt->isDone()?}
    Progress -->|Yes| Increment["iteration++"]
    CheckDone -->|Yes| Success["Return fully typed stmt"]
    CheckDone -->|No| DefaultUnify["Try default type unification<br/>Apply generic defaults<br/>Seal dynamic unions"]
    DefaultUnify --> AnyProgress{Applied defaults?}
    AnyProgress -->|Yes| Increment
    AnyProgress -->|No| Fail["Return nullptr"]
    Increment --> Check
    Error --> End["Error"]
    Success --> End
    Fail --> End
```

**Diagram: The Iterative Type Inference Loop in `inferTypes()`**

Sources: [codon/parser/visitors/typecheck/infer.cpp:45-167]()

### Key Constants and Limits

| Constant | Value | Purpose |
|----------|-------|---------|
| `MAX_TYPECHECK_ITER` | 1000 | Maximum inference iterations before timeout |
| `MAX_REALIZATION_DEPTH` | 200 | Maximum depth for nested type realizations |
| `MAX_STATIC_ITER` | 1024 | Maximum iterations for static evaluation |

Sources: [codon/parser/visitors/typecheck/infer.cpp:20](), [codon/parser/cache.h:43-44]()

---

## The Unification Process

Unification is the core operation that determines if two types are compatible and merges their constraints. The operation is **destructive** - it modifies both types during the process.

### The `unify()` Operation

The `Type::unify()` method takes two parameters:
- `typ`: The type to unify with
- `undo`: A `Type::Unification` structure to track changes for potential rollback

Returns:
- `-1`: Unification failed (types are incompatible)
- `≥ 0`: Unification succeeded (higher scores indicate "better" matches)

```mermaid
flowchart TD
    Start["unify(type_a, type_b, undo)"] --> CheckSame{type_a == type_b?}
    CheckSame -->|Yes| Return0["return 0<br/>(identical, no work)"]
    CheckSame -->|No| FollowLinks["Follow type->follow()<br/>to resolve LinkTypes"]
    FollowLinks --> Dispatch{What kind of types?}
    
    Dispatch -->|Both ClassType| ClassUnify["ClassType::unify()<br/>Match name and generics"]
    Dispatch -->|Both FuncType| FuncUnify["FuncType::unify()<br/>Match signature and parent"]
    Dispatch -->|LinkType involved| LinkUnify["LinkType::unify()<br/>Handle Unbound/Generic/Link"]
    
    ClassUnify --> CheckGenerics{All generics unify?}
    CheckGenerics -->|No| Fail["return -1"]
    CheckGenerics -->|Yes| Success["return score"]
    
    FuncUnify --> CheckSig{Signature matches?}
    CheckSig -->|No| Fail
    CheckSig -->|Yes| Success
    
    LinkUnify --> LinkKind{LinkType kind?}
    LinkKind -->|Link| FollowLink["Follow link->type<br/>recursively unify"]
    LinkKind -->|Unbound| UnboundUnify["Bind unbound to typ<br/>Record in undo->linked"]
    LinkKind -->|Generic| GenericCheck{Generic IDs match?}
    
    GenericCheck -->|Yes| Return1["return 1"]
    GenericCheck -->|No| Fail
    
    UnboundUnify --> OccursCheck{occurs(typ)?}
    OccursCheck -->|Yes| Fail
    OccursCheck -->|No| Bind["Link unbound to typ<br/>Adjust levels"]
    
    Bind --> Success
    FollowLink --> Dispatch
    
    Fail --> End["return -1"]
    Success --> End
    Return0 --> End
    Return1 --> End
```

**Diagram: Type Unification Decision Tree**

Sources: [codon/parser/visitors/typecheck/infer.cpp:26-43](), [codon/parser/ast/types/link.cpp:31-100](), [codon/parser/ast/types/class.cpp:53-235]()

### Unification Tracking and Rollback

The `Type::Unification` structure tracks all destructive changes to enable rollback:

```mermaid
classDiagram
    class Unification {
        +vector~shared_ptr~Type~~ linked
        +vector~pair~Type*, int~~ leveled
        +vector~shared_ptr~Type~~ traits
        +vector~shared_ptr~Type~~ statics
        +undo() void
    }
    
    class LinkType {
        +Kind kind
        +int id
        +int level
        +TypePtr type
        +unify(Type*, Unification*) int
    }
    
    Unification --> LinkType : tracks changes to
    
    note for Unification "linked: Types that were bound\nleveled: Level adjustments\ntraits: Trait assignments\nstatics: Static kind changes"
```

**Diagram: Unification Tracking Structure**

The `undo()` method reverses all recorded changes:

| Field | Purpose | Restoration |
|-------|---------|-------------|
| `linked` | Unbound types that were bound to other types | Reset `kind` to Unbound and clear `type` |
| `leveled` | Type levels that were adjusted | Restore original `level` |
| `traits` | Trait constraints that were added | Clear `trait` |
| `statics` | Static kind changes | Restore original `staticKind` |

Sources: [codon/parser/ast/types/type.h:41-56](), [codon/parser/ast/types/link.cpp:210-228]()

### Example Unification Scenarios

```mermaid
flowchart LR
    subgraph "Scenario 1: Unbound with Concrete"
        U1["?1: Unbound"] -->|"unify(?1, int)"| L1["?1 → int<br/>(Link)"]
    end
    
    subgraph "Scenario 2: Class with Generics"
        C1["List[?2]"] -->|"unify(List[int])"| C2["List[int]<br/>(?2 → int)"]
    end
    
    subgraph "Scenario 3: Function Signature"
        F1["(T, T) -> T"] -->|"unify((int, int) -> int)"| F2["(int, int) -> int<br/>(T → int)"]
    end
    
    subgraph "Scenario 4: Incompatible Types"
        I1["int"] -->|"unify(str)"| I2["FAIL<br/>return -1"]
    end
```

**Diagram: Common Unification Scenarios**

Sources: [codon/parser/visitors/typecheck/infer.cpp:26-43](), [codon/parser/ast/types/link.cpp:31-100]()

---

## Type Instantiation and Generalization

Type inference relies on two key transformations to convert between generic type parameters and fresh type variables.

### Instantiation: Generic to Unbound

The `instantiate()` method creates fresh type variables from generic types, allowing the same generic function or class to be used with different concrete types:

```mermaid
flowchart TD
    Start["instantiate(atLevel)"] --> HasCache{cache param<br/>provided?}
    HasCache -->|No| CreateCache["cache = new map"]
    HasCache -->|Yes| UseCache["Use provided cache"]
    
    CreateCache --> Process
    UseCache --> Process
    
    Process["Process type recursively"] --> TypeCheck{Type kind?}
    
    TypeCheck -->|LinkType<br/>Generic| GenericInst["Create new Unbound<br/>id = unboundCount++<br/>level = atLevel"]
    TypeCheck -->|LinkType<br/>Unbound| KeepUnbound["Return unbound as-is"]
    TypeCheck -->|LinkType<br/>Link| FollowInst["Recursively instantiate<br/>linked type"]
    TypeCheck -->|ClassType| ClassInst["Instantiate all generics<br/>Return new ClassType"]
    TypeCheck -->|FuncType| FuncInst["Instantiate funcGenerics<br/>and parent"]
    
    GenericInst --> CacheIt{Generic ID<br/>in cache?}
    CacheIt -->|Yes| ReuseUnbound["Return cached unbound<br/>(consistent instantiation)"]
    CacheIt -->|No| StoreCache["Store new unbound in cache<br/>Return unbound"]
    
    KeepUnbound --> Return
    FollowInst --> Return
    ClassInst --> Return
    FuncInst --> Return
    ReuseUnbound --> Return
    StoreCache --> Return["Return instantiated type"]
```

**Diagram: Type Instantiation Process**

Key aspects:
- **Fresh variables**: Each generic `#N` becomes a new unbound `?id` with `id = unboundCount++`
- **Caching**: The `cache` map ensures that the same generic is consistently mapped to the same unbound within a single instantiation
- **Level tracking**: New unbounds are created at `atLevel` to control generalization scope

Sources: [codon/parser/ast/types/link.cpp:103-134](), [codon/parser/ast/types/class.cpp:329-359](), [codon/parser/ast/types/function.cpp:55-70]()

### Generalization: Unbound to Generic

The `generalize()` method converts unbound type variables to generic parameters when a function or type is being defined:

```mermaid
flowchart TD
    Start["generalize(atLevel)"] --> Process["Process type recursively"]
    
    Process --> TypeCheck{Type kind?}
    
    TypeCheck -->|LinkType<br/>Unbound| CheckLevel{unbound.level<br/>> atLevel?}
    CheckLevel -->|Yes| ToGeneric["Convert to Generic<br/>kind = Generic<br/>Keep same ID"]
    CheckLevel -->|No| KeepUnbound["Return unbound as-is<br/>(belongs to outer scope)"]
    
    TypeCheck -->|LinkType<br/>Generic| KeepGeneric["Return generic as-is"]
    TypeCheck -->|LinkType<br/>Link| FollowGen["Recursively generalize<br/>linked type"]
    TypeCheck -->|ClassType| ClassGen["Generalize all generics<br/>Return new ClassType"]
    TypeCheck -->|FuncType| FuncGen["Generalize funcGenerics<br/>and parent"]
    
    ToGeneric --> Return
    KeepUnbound --> Return
    KeepGeneric --> Return
    FollowGen --> Return
    ClassGen --> Return
    FuncGen --> Return["Return generalized type"]
```

**Diagram: Type Generalization Process**

The level-based approach ensures that only type variables introduced within the current function/class definition are generalized:

| Level Comparison | Action | Meaning |
|------------------|--------|---------|
| `unbound.level > atLevel` | Generalize | Variable belongs to current scope |
| `unbound.level ≤ atLevel` | Keep as unbound | Variable belongs to outer scope |

Sources: [codon/parser/ast/types/link.cpp:136-166](), [codon/parser/ast/types/class.cpp:361-373](), [codon/parser/ast/types/function.cpp:44-53]()

### Instantiation Example

Consider a generic function `def foo[T](x: T) -> T`:

```mermaid
flowchart LR
    subgraph "Generic Definition"
        G1["FuncType:<br/>T (#1)<br/>params: [T]<br/>return: T"]
    end
    
    subgraph "First Call: foo(5)"
        I1["instantiate(level=1)"] --> U1["FuncType:<br/>?256<br/>params: [?256]<br/>return: ?256"]
        U1 --> Unify1["unify(?256, int)"] --> R1["FuncType:<br/>int<br/>params: [int]<br/>return: int"]
    end
    
    subgraph "Second Call: foo('hello')"
        I2["instantiate(level=1)"] --> U2["FuncType:<br/>?257<br/>params: [?257]<br/>return: ?257"]
        U2 --> Unify2["unify(?257, str)"] --> R2["FuncType:<br/>str<br/>params: [str]<br/>return: str"]
    end
    
    G1 --> I1
    G1 --> I2
```

**Diagram: Generic Function Instantiation Example**

Sources: [codon/parser/visitors/typecheck/infer.cpp:172-232]()

---

## LinkType States and Transitions

`LinkType` is the fundamental type used during inference, representing three distinct states:

### State Definitions

```mermaid
stateDiagram-v2
    [*] --> Unbound: Create fresh<br/>type variable
    Unbound --> Link: unify() binds<br/>to concrete type
    Unbound --> Generic: generalize()<br/>at function definition
    Generic --> Unbound: instantiate()<br/>at function call
    Link --> [*]: Follow to<br/>concrete type
    
    note right of Unbound
        ?N (e.g., ?256)
        level: scope depth
        defaultType: fallback
        trait: constraint
    end note
    
    note right of Generic
        #N (e.g., #1)
        genericName: "T"
        Immutable ID
    end note
    
    note right of Link
        Points to resolved type
        Transparent wrapper
    end note
```

**Diagram: LinkType State Transitions**

### LinkType Structure

| Field | Type | Purpose |
|-------|------|---------|
| `kind` | `Kind` enum | Current state: Unbound, Generic, or Link |
| `id` | `int` | Unique identifier for the type variable |
| `level` | `int` | Scope depth for generalization |
| `type` | `TypePtr` | Target type (only set for Link state) |
| `staticKind` | `LiteralKind` | Whether this is a static type (Int/String/Bool/Runtime) |
| `trait` | `shared_ptr<Trait>` | Optional trait constraint (e.g., TypeTrait, CallableTrait) |
| `genericName` | `string` | Human-readable name for generics (e.g., "T", "U") |
| `defaultType` | `TypePtr` | Fallback type if unification fails |
| `passThrough` | `bool` | Allow unrealized during function realization |

Sources: [codon/parser/ast/types/link.h:15-74](), [codon/parser/ast/types/link.cpp:13-29]()

### Unbound Type Resolution

When an unbound type variable is unified with a concrete type, the system must check for recursive definitions:

```mermaid
flowchart TD
    Start["unify(unbound ?N, type T)"] --> OccursCheck{"occurs(?N, T)?<br/>(recursive check)"}
    
    OccursCheck -->|Yes| Fail["return -1<br/>(prevents infinite types)"]
    OccursCheck -->|No| CheckLevel{"T has unbounds<br/>with level > ?N.level?"}
    
    CheckLevel -->|Yes| AdjustLevels["Lower their levels<br/>to ?N.level<br/>(Record in undo.leveled)"]
    CheckLevel -->|No| Bind
    
    AdjustLevels --> Bind["?N.kind = Link<br/>?N.type = T<br/>(Record in undo.linked)"]
    
    Bind --> Success["return score"]
    
    Fail --> End
    Success --> End
```

**Diagram: Unbound Type Binding with Occurs Check**

The **occurs check** prevents creation of infinite types like `?1 = List[?1]` by detecting when an unbound appears within the type it's being unified with.

The **level adjustment** ensures that type variables from inner scopes don't escape to outer scopes, maintaining proper scoping for generalization.

Sources: [codon/parser/ast/types/link.cpp:69-100](), [codon/parser/ast/types/link.cpp:168-208]()

---

## Type Realization

Once types are fully inferred and instantiated, they must be **realized** to create corresponding IR types and generate code.

### The `realize()` Process

```mermaid
flowchart TD
    Start["realize(type)"] --> CanRealize{type->canRealize()?}
    
    CanRealize -->|No| ReturnNull["return nullptr<br/>(type has unresolved unbounds)"]
    CanRealize -->|Yes| CheckKind{Type kind?}
    
    CheckKind -->|FuncType| RealizeFunc["realizeFunc(funcType)<br/>Create IR function stub"]
    CheckKind -->|ClassType| RealizeType["realizeType(classType)<br/>Create IR type stub"]
    
    RealizeFunc --> CheckCache1{Already realized?}
    CheckCache1 -->|Yes| ReturnCached1["return cached<br/>realization"]
    CheckCache1 -->|No| InferFuncBody["inferTypes(funcBody)<br/>Typecheck function"]
    
    InferFuncBody --> BodyDone{Body typechecked?}
    BodyDone -->|No| ReturnNull
    BodyDone -->|Yes| MakeIRFunc["makeIRFunction()<br/>Create ir::Func"]
    
    MakeIRFunc --> CacheFunc["Store in<br/>realizations map"]
    CacheFunc --> AddPending["Add to<br/>pendingRealizations"]
    
    RealizeType --> CheckCache2{Already realized?}
    CheckCache2 -->|Yes| ReturnCached2["return cached<br/>realization"]
    CheckCache2 -->|No| RealizeFields["Realize all<br/>field types"]
    
    RealizeFields --> FieldsDone{All fields realized?}
    FieldsDone -->|No| ReturnNull
    FieldsDone -->|Yes| MakeIRType["makeIRType()<br/>Create ir::types::Type"]
    
    MakeIRType --> CacheType["Store in<br/>realizations map"]
    
    ReturnNull --> End
    ReturnCached1 --> End
    ReturnCached2 --> End
    AddPending --> End["return realized type"]
    CacheType --> End
```

**Diagram: Type Realization Process**

### Realization Keys and Caching

Each realized type/function is stored with a unique **realized name** that includes all concrete type parameters:

| Generic Type | Instantiation | Realized Name |
|--------------|---------------|---------------|
| `List[T]` | `T = int` | `List[int]` |
| `Dict[K,V]` | `K = str, V = int` | `Dict[str,int]` |
| `foo[T](x: T) -> T` | `T = float` | `foo[float]` |
| `Optional[T]` | `T = List[int]` | `Optional[List[int]]` |

The realization cache prevents duplicate work and ensures type/function identity:

```mermaid
graph LR
    subgraph "Cache Structure"
        Classes["classes map<br/>(canonical name → Class)"]
        Realizations["realizations map<br/>(realized name → ClassRealization)"]
        IR["ir: ir::types::Type*"]
        
        Classes --> Realizations
        Realizations --> IR
    end
    
    subgraph "Realization Lookup"
        Req["realize(List[int])"]
        Check{"realizations[List[int]]<br/>exists?"}
        Hit["Return cached<br/>ir::types::Type*"]
        Miss["Create new<br/>realization"]
        
        Req --> Check
        Check -->|Yes| Hit
        Check -->|No| Miss
    end
```

**Diagram: Type Realization Caching**

Sources: [codon/parser/visitors/typecheck/infer.cpp:172-232](), [codon/parser/visitors/typecheck/infer.cpp:234-335](), [codon/parser/visitors/typecheck/infer.cpp:337-540]()

### Function Realization Depth Limit

To prevent infinite recursion during realization of mutually recursive or deeply nested generic functions, the system enforces `MAX_REALIZATION_DEPTH`:

```mermaid
flowchart TD
    Start["realizeFunc(funcType)"] --> CheckDepth{getRealizationDepth()<br/>> MAX_REALIZATION_DEPTH?}
    
    CheckDepth -->|Yes| Error["E(Error::MAX_REALIZATION)<br/>'maximum realization depth exceeded'"]
    CheckDepth -->|No| PushBase["ctx->bases.push_back()<br/>(track realization stack)"]
    
    PushBase --> AddBlock["ctx->addBlock()<br/>(new scope)"]
    AddBlock --> InferBody["inferTypes(ast->suite)"]
    InferBody --> PopBlock["ctx->popBlock()"]
    PopBlock --> PopBase["ctx->bases.pop_back()"]
    
    Error --> End
    PopBase --> End["Return realization"]
```

**Diagram: Function Realization with Depth Tracking**

Sources: [codon/parser/visitors/typecheck/infer.cpp:337-540](), [codon/parser/cache.h:43]()

---

## Default Type Handling

When inference reaches a fixed point with unresolved types, the system attempts to apply default types before failing:

### Default Type Application

```mermaid
flowchart TD
    Start["inferTypes() iteration"] --> Progress{changedNodes > 0?}
    Progress -->|Yes| Continue["Continue next iteration"]
    Progress -->|No| Done{stmt->isDone()?}
    
    Done -->|Yes| Success["Return typed stmt"]
    Done -->|No| Defaults["Try default types"]
    
    Defaults --> UnionDefault["For dynamic Union types:<br/>seal() the union"]
    UnionDefault --> ExplicitDefault["For unbounds with defaultType:<br/>unify(unbound, defaultType)"]
    
    ExplicitDefault --> ImplicitDefault["For compiler-generated unbounds:<br/>(e.g., optional unwrap)<br/>unify with NoneType"]
    
    ImplicitDefault --> CheckProgress{Applied any defaults?}
    CheckProgress -->|Yes| Continue
    CheckProgress -->|No| Fail["Return nullptr<br/>(unresolvable)"]
    
    Continue --> Start
    Success --> End
    Fail --> End
```

**Diagram: Default Type Resolution Strategy**

### Default Type Sources

| Unbound Source | Default Type | Example |
|----------------|-------------|---------|
| Generic with default | Specified type | `def foo[T = int](x: T)` → `T` defaults to `int` |
| Union type | `Union[NoneType]` | `Union[?1]` → `Union[NoneType]` if `?1` unresolved |
| Optional unwrap placeholder | `NoneType` | Compiler-generated variables |
| Return type placeholder | `NoneType` | Function with no return statements |

Sources: [codon/parser/visitors/typecheck/infer.cpp:116-164]()

---

## Summary

The Codon type inference system implements Algorithm W through:

1. **Iterative refinement**: Up to `MAX_TYPECHECK_ITER` passes refine types
2. **Destructive unification**: `unify()` modifies types but supports rollback via `Unification`
3. **Level-based generalization**: Converts unbounds to generics based on scope depth
4. **Fresh instantiation**: Creates new unbounds from generics for each call site
5. **Realization caching**: Prevents duplicate IR generation for the same concrete types
6. **Default fallbacks**: Applies sensible defaults when inference stalls

The system handles complex scenarios including:
- Recursive types with occurs checking
- Higher-rank polymorphism through explicit instantiation
- Trait constraints on type variables
- Static types (compile-time known values)
- Union and optional types with delayed sealing
- Partial function application with masked arguments

Sources: [codon/parser/visitors/typecheck/infer.cpp:1-755](), [codon/parser/ast/types/link.cpp:1-228](), [codon/parser/ast/types/class.cpp:1-516](), [codon/parser/ast/types/function.cpp:1-176]()

---

