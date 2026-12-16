<!-- source: DeepWiki mcp.deepwiki.com · repo exaloop/codon · extra page Type Representation · fetched 2026-11-17 -->

# Type Representation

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

</details>



This page documents the internal representation of types in the Codon compiler's type system. It covers the data structures used to represent types during compilation, including the type hierarchy, generic parameters, and type variable states. For information about how types are unified and inferred, see [Type Inference and Unification](#4.3.2). For how types are checked during semantic analysis, see [Type Checking](#4.4).

## Type System Architecture

The Codon type system represents all types as instances of classes derived from the `Type` base class. The system uses a shared pointer model where types are mutable and can be modified during type inference. Each type maintains a pointer to the `Cache` object which holds global compilation state.

**Type Class Hierarchy**

```mermaid
graph TB
    Type["Type<br/>(base class)"]
    Type --> ClassType["ClassType<br/>Classes, tuples, unions"]
    Type --> LinkType["LinkType<br/>Type variables & links"]
    ClassType --> FuncType["FuncType<br/>Function signatures"]
    
    Type -.interface.-> unify["unify(Type*, Unification*)"]
    Type -.interface.-> generalize["generalize(int atLevel)"]
    Type -.interface.-> instantiate["instantiate(...)"]
    Type -.interface.-> canRealize["canRealize()"]
    Type -.interface.-> debugString["debugString(char mode)"]
    
    ClassType -.has.-> Generic["Generic struct<br/>name, type, id, staticKind"]
    LinkType -.has.-> Kind["Kind enum<br/>Unbound | Generic | Link"]
    FuncType -.has.-> FunctionStmt["FunctionStmt* ast"]
```

Sources: [codon/parser/ast/types/type.h:40-132](), [codon/parser/ast/types/class.h:18-86](), [codon/parser/ast/types/function.h:23-62](), [codon/parser/ast/types/link.h:15-74]()

## The Type Base Class

The `Type` class defines the interface for all types in the system. It provides three core operations required for Hindley-Milner type inference: `unify`, `generalize`, and `instantiate`.

### Core Interface

| Method | Purpose | Returns |
|--------|---------|---------|
| `unify(Type*, Unification*)` | Unify two types destructively | Score: -1 (failure) or ≥0 (success) |
| `generalize(int atLevel)` | Convert unbounds to generics | New type with generics |
| `instantiate(int atLevel, ...)` | Convert generics to unbounds | New type with fresh unbounds |
| `follow()` | Follow `LinkType` chains | Final type |
| `canRealize()` | Check if type can be realized | `true` if realizable |
| `isInstantiated()` | Check if fully instantiated | `true` if no unbounds/generics |

Sources: [codon/parser/ast/types/type.h:58-96]()

### Unification Tracking

The `Type::Unification` structure tracks destructive modifications during unification to support rollback:

```mermaid
graph LR
    Unification["Type::Unification"]
    Unification --> linked["linked: vector&lt;TypePtr&gt;<br/>Types that were linked"]
    Unification --> leveled["leveled: vector&lt;pair&lt;TypePtr, int&gt;&gt;<br/>Types whose level changed"]
    Unification --> traits["traits: vector&lt;TypePtr&gt;<br/>Types with assigned traits"]
    Unification --> statics["statics: vector&lt;TypePtr&gt;<br/>Types with changed static status"]
    
    Unification --> undo["undo()<br/>Reverse all modifications"]
```

The unification process is destructive - it modifies both types being unified. The `Unification` structure records all changes so they can be reversed if needed during type inference iterations.

Sources: [codon/parser/ast/types/type.h:43-56]()

### Type Identification Methods

The `Type` base class provides virtual methods that return casts to specific type subclasses:

| Method | Returns | Purpose |
|--------|---------|---------|
| `getFunc()` | `FuncType*` | Cast to function type |
| `getClass()` | `ClassType*` | Cast to class type |
| `getPartial()` | `ClassType*` | Cast to partial application type |
| `getLink()` | `LinkType*` | Cast to link type |
| `getUnbound()` | `LinkType*` | Cast to unbound type variable |
| `getStatic()` | `StaticType*` | Cast to static type |
| `getIntStatic()` | `IntStaticType*` | Cast to integer static |
| `getStrStatic()` | `StrStaticType*` | Cast to string static |
| `getBoolStatic()` | `BoolStaticType*` | Cast to boolean static |
| `getUnion()` | `UnionType*` | Cast to union type |

These methods return `nullptr` for incompatible types and avoid explicit casting throughout the codebase.

Sources: [codon/parser/ast/types/type.h:110-119]()

## ClassType: Classes and Concrete Types

`ClassType` represents all concrete types in Codon including classes, tuples, named tuples, unions, and partial applications. Each `ClassType` has a name and a list of generic parameters.

### ClassType Structure

```mermaid
graph TB
    ClassType["ClassType"]
    ClassType --> name["name: string<br/>Canonical type name"]
    ClassType --> generics["generics: vector&lt;Generic&gt;<br/>Type parameters"]
    ClassType --> hiddenGenerics["hiddenGenerics: vector&lt;Generic&gt;<br/>Hidden type parameters"]
    ClassType --> isTuple["isTuple: bool<br/>Whether this is a tuple"]
    
    Generic["Generic struct"]
    Generic --> gname["name: string<br/>Parameter name"]
    Generic --> gid["id: int<br/>Unique identifier"]
    Generic --> gtype["type: TypePtr<br/>Resolved type"]
    Generic --> gstatic["staticKind: LiteralKind<br/>Runtime|Int|String|Bool"]
    
    generics -.contains.-> Generic
```

Sources: [codon/parser/ast/types/class.h:18-86](), [codon/parser/ast/types/class.cpp:45-51]()

### Generic Parameters

Each generic parameter in a `ClassType` is represented by the `Generic` struct with four fields:

- **name**: The parameter name (e.g., `"T"`, `"K"`, `"V"`)
- **id**: A unique numeric identifier for the generic
- **type**: A `TypePtr` pointing to the resolved type (or a `LinkType` if unresolved)
- **staticKind**: Indicates if this is a static parameter (e.g., `N` in `Int[N]`)

The `Generic` struct provides its own `generalize()` and `instantiate()` methods that handle static types specially - non-static references to static types are converted to their non-static equivalents.

Sources: [codon/parser/ast/types/class.h:23-43](), [codon/parser/ast/types/class.cpp:12-43]()

### Special ClassType Instances

**ClassType Examples by Name**

```mermaid
graph LR
    subgraph "Basic Types"
        Int["int"]
        IntN["Int[N: int]<br/>generics: [N]"]
        Float["float"]
        Str["str"]
    end
    
    subgraph "Container Types"
        List["List[T]<br/>generics: [T]"]
        Dict["Dict[K,V]<br/>generics: [K, V]"]
        Tuple["Tuple[T1, T2, ...]<br/>generics: [T1, T2, ...]"]
    end
    
    subgraph "Special Types"
        Union["Union[T1|T2|...]<br/>generics: [Tuple[T1,T2,...]]"]
        Partial["Partial[...]<br/>generics: [mask, args, kwargs, func]"]
        NTuple["__NTuple__[N, T]<br/>generics: [N, T]"]
    end
```

**Tuple Types**: When `isTuple` is `true`, the type is a record/tuple. Regular tuples have name `TYPE_TUPLE`, while named tuples have name `"NamedTuple"` with a static int generic pointing to the tuple ID in `cache->generatedTupleNames`.

**Union Types**: Union types have name `"Union"` with a single generic containing a tuple of the union members. The `realizedName()` formats these as `"T1 | T2 | ..."`.

**Partial Types**: Partial application types have name `"Partial"` with four generics:
1. A string static containing the mask of applied arguments
2. A tuple of instantiated argument types
3. A named tuple of keyword arguments
4. A wrapper tuple containing the function type

Sources: [codon/parser/ast/types/class.cpp:232-354]()

### ClassType Unification

The `ClassType::unify()` method implements special cases for type compatibility:

**Special Unification Cases**

```mermaid
graph TD
    start["unify(Type* typ)"]
    start --> check1{"typ is ClassType?"}
    check1 -->|Yes| check2{"Special case?"}
    check1 -->|No| link["Handle LinkType"]
    
    check2 -->|"int ↔ Int[64]"| int_case["Unify with Int[64]"]
    check2 -->|"unrealized_type"| unrealized["Instantiate and unify"]
    check2 -->|"__NTuple__"| ntuple["Handle N-tuple unification"]
    check2 -->|"Normal"| normal["Check names match"]
    
    normal --> generics["Unify all generics"]
    generics --> hidden["Unify hidden generics"]
    hidden --> return["Return score"]
    
    int_case --> return
    unrealized --> return
    ntuple --> return
    link --> return
```

Key unification rules:
- `int` and `Int[64]` are compatible
- `unrealized_type` instantiates both sides before unifying
- `__NTuple__[N, T]` can unify with regular tuples if sizes match
- Type names must match exactly for normal classes
- Generic counts must match

Sources: [codon/parser/ast/types/class.cpp:53-158]()

## FuncType: Function Types

`FuncType` extends `ClassType` to represent function signatures. It inherits a `ClassType` base that realizes `Function[args_tuple, return_type]` and adds function-specific metadata.

### FuncType Structure

```mermaid
graph TB
    FuncType["FuncType extends ClassType"]
    FuncType --> base["ClassType base<br/>Function[args, return]"]
    FuncType --> ast["ast: FunctionStmt*<br/>Canonical AST node"]
    FuncType --> funcGenerics["funcGenerics: vector&lt;Generic&gt;<br/>Function-level generics"]
    FuncType --> funcParent["funcParent: TypePtr<br/>Enclosing class/function"]
    
    base --> generics0["generics[0]: Tuple[arg types]"]
    base --> generics1["generics[1]: return type"]
    
    funcGenerics -.example.-> T["T in def foo[T](x: T)"]
    funcParent -.example.-> Class["Class in class C:<br/>  def method(self)"]
```

The `FuncType` maintains two levels of generics:
1. **Class generics** (inherited): Arguments and return type in `Function[Tuple[...], RetType]`
2. **Function generics** (funcGenerics): Function-level type parameters like `T` in `def foo[T](...)`

Sources: [codon/parser/ast/types/function.h:23-62](), [codon/parser/ast/types/function.cpp:13-16]()

### FuncType Methods

`FuncType` provides convenience methods for accessing function components:

| Method | Returns | Purpose |
|--------|---------|---------|
| `getRetType()` | `Type*` | Return type (`generics[1]`) |
| `getFuncName()` | `string` | Function name from AST |
| `getParentType()` | `Type*` | Enclosing class or function |
| `operator[](size_t i)` | `Type*` | i-th argument type |
| `size()` | `size_t` | Number of arguments |
| `begin()`/`end()` | Iterator | Iterate over arguments |

Sources: [codon/parser/ast/types/function.cpp:198-217]()

### FuncType Unification

Function unification requires matching:
1. Function names
2. Parent types (if present)
3. Function generics (must have same count)
4. Base `ClassType` unification (arguments and return)

The parent type comparison ensures methods from different classes don't unify even if they have the same name and signature.

Sources: [codon/parser/ast/types/function.cpp:18-42]()

### Function Realization

`FuncType::canRealize()` implements special logic for functions with the `Attr::AllowPassThrough` attribute. These functions can be realized even with unresolved argument types, as long as the unresolved types are unbound (not generic) and marked as `passThrough`.

Sources: [codon/parser/ast/types/function.cpp:103-126]()

## LinkType: Type Variables and References

`LinkType` is the most versatile type, representing three distinct states in the type system: unbound type variables, generic type parameters, and links to resolved types.

### LinkType States

```mermaid
stateDiagram-v2
    [*] --> Unbound: Fresh type variable<br/>id = new_id
    Unbound --> Link: unify() succeeds<br/>links to concrete type
    Unbound --> Generic: generalize(level)<br/>level >= atLevel
    Generic --> Unbound: instantiate()<br/>creates fresh unbound
    
    note right of Unbound
        ?id - Unknown type
        level tracks nesting
        can have trait constraint
    end note
    
    note right of Generic
        #id - Type parameter
        e.g., T, K, V
        level = 0
    end note
    
    note right of Link
        Resolved reference
        type != nullptr
        follows to final type
    end note
```

Sources: [codon/parser/ast/types/link.h:15-74](), [codon/parser/ast/types/link.cpp:12-29]()

### LinkType Fields

```mermaid
graph TB
    LinkType["LinkType"]
    LinkType --> kind["kind: Kind<br/>Unbound | Generic | Link"]
    LinkType --> id["id: int<br/>Unique identifier"]
    LinkType --> level["level: int<br/>Type-checking nesting level"]
    LinkType --> type["type: TypePtr<br/>Resolved type (Link only)"]
    LinkType --> staticKind["staticKind: LiteralKind<br/>Runtime | Int | String | Bool"]
    LinkType --> trait["trait: shared_ptr&lt;Trait&gt;<br/>Constraint on unbound"]
    LinkType --> genericName["genericName: string<br/>Display name (e.g., 'T')"]
    LinkType --> defaultType["defaultType: TypePtr<br/>Fallback if unresolved"]
    LinkType --> passThrough["passThrough: bool<br/>Allow unrealized in functions"]
```

**Field Descriptions:**

- **kind**: Current state (Unbound/Generic/Link)
- **id**: Unique identifier, preserved through generalization
- **level**: Nesting depth when created (used for generalization)
- **type**: Points to resolved type (only for Link state)
- **staticKind**: Whether this is a static type parameter
- **trait**: Optional constraint (e.g., `T: Hashable`)
- **genericName**: Pretty-print name (e.g., `"T"` instead of `"#42"`)
- **defaultType**: Type to use if unbound remains unresolved
- **passThrough**: Allows function realization with this type unresolved

Sources: [codon/parser/ast/types/link.h:17-34]()

### LinkType Unification

The `LinkType::unify()` method handles three cases:

**LinkType Unification Cases**

```mermaid
graph TD
    start["LinkType::unify(Type* typ)"]
    start --> check_kind{"this->kind?"}
    
    check_kind -->|Link| follow["Follow link:<br/>this->type->unify(typ)"]
    check_kind -->|Generic| generic["Generic case:<br/>Must match IDs"]
    check_kind -->|Unbound| unbound["Unbound unification"]
    
    unbound --> check_static{"Static kinds<br/>compatible?"}
    check_static -->|No| adjust_static["Adjust static kind"]
    check_static -->|Yes| check_typ{"typ type?"}
    
    check_typ -->|LinkType| handle_link["Handle other link"]
    check_typ -->|Other| check_occurs["Check occurs(typ):<br/>Prevent recursion"]
    
    check_occurs -->|Recursive| fail["Return -1"]
    check_occurs -->|OK| check_trait{"Has trait?"}
    
    check_trait -->|Yes| unify_trait["trait->unify(typ)"]
    unify_trait --> link_type["Link this to typ"]
    check_trait -->|No| link_type
    
    link_type --> record_undo["Record in Unification:<br/>- undo->linked.push_back(this)<br/>- this->kind = Link<br/>- this->type = typ"]
    
    generic --> match_id{"IDs match?"}
    match_id -->|Yes| return_1["Return 1"]
    match_id -->|No| return_neg1["Return -1"]
    
    follow --> return["Return result"]
    record_undo --> return_0["Return 0"]
    fail --> return_neg1
    return_1 --> return
    return_neg1 --> return
    return_0 --> return
```

Key points:
- Link state: Delegates to the linked type
- Generic state: Only unifies with identical generic IDs (or returns 1 for non-destructive unification)
- Unbound state: The core unification logic
  - Checks for static kind compatibility
  - Prevents recursive types via `occurs()` check
  - Verifies trait constraints
  - Links this type to `typ` (destructive if `undo` is provided)

Sources: [codon/parser/ast/types/link.cpp:31-94]()

### LinkType State Transitions

**Generalization**: Converts unbound to generic if level is high enough

```
?42 (level=5) --generalize(atLevel=3)--> #42  (Generic)
?42 (level=2) --generalize(atLevel=3)--> ?42  (Unchanged)
```

**Instantiation**: Creates fresh unbound from generic

```
#42 --instantiate(atLevel=7, id=999)--> ?999 (level=7, Unbound)
```

The instantiation cache ensures multiple references to the same generic map to the same unbound: `Dict[T, List[T]]` becomes `Dict[?999, List[?999]]`, not `Dict[?999, List[?1000]]`.

Sources: [codon/parser/ast/types/link.cpp:96-144]()

### Follow Operation

The `follow()` method traverses Link chains to find the final type:

```
LinkType(Link) -> LinkType(Link) -> ClassType("int")
                                    ^^^^^^^^^
                                    follow() returns this
```

This is essential because unification can create chains of links, and we need to access the underlying concrete type.

Sources: [codon/parser/ast/types/link.cpp:146-151]()

## Type Representation Examples

**Example 1: Simple Type**

```
def foo(x: int) -> str:
    return str(x)
```

The function type is represented as:
```
FuncType {
  ast: <FunctionStmt for foo>
  funcGenerics: []
  funcParent: nullptr
  (ClassType base) {
    name: "Function"
    generics: [
      { type: ClassType("Tuple", [ClassType("int")]) },  // args
      { type: ClassType("str") }                          // return
    ]
  }
}
```

**Example 2: Generic Function**

```
def identity[T](x: T) -> T:
    return x
```

Initial representation (before type checking):
```
FuncType {
  funcGenerics: [
    { name: "T", type: LinkType(Generic, id=42, genericName="T") }
  ]
  generics: [
    { type: ClassType("Tuple", [LinkType(Generic, id=42)]) },
    { type: LinkType(Generic, id=42) }
  ]
}
```

**Example 3: Partial Application**

```
def add(x: int, y: int) -> int:
    return x + y

partial_add = add(5, ...)
```

The `partial_add` type:
```
ClassType {
  name: "Partial"
  generics: [
    { type: StrStaticType("10") },              // mask: '1' and '0'
    { type: ClassType("Tuple", [int]) },        // instantiated args
    { type: ClassType("NamedTuple", []) },      // kwargs (empty)
    { type: ClassType("Tuple", [FuncType]) }    // wrapper with function
  ]
}
```

Sources: [codon/parser/ast/types/class.cpp:248-291](), [codon/parser/ast/types/class.cpp:336-354]()

## Type String Representations

Types provide multiple string representations for different purposes:

| Method | Mode | Purpose | Example |
|--------|------|---------|---------|
| `debugString(0)` | Pretty | User-facing error messages | `List[int]`, `Dict[str, int]` |
| `debugString(1)` | LLVM | Internal representation | `List[int]`, `Dict[str,int]` |
| `debugString(2)` | Debug | Full type details | `List[T=int]`, `foo[T=#42;x=int]` |
| `realizedName()` | Realization | Type realization cache key | `List[int]`, `foo[int]` |
| `toString()` | Wrapper | Calls `debugString(1)` | Same as mode 1 |
| `prettyString()` | Wrapper | Calls `debugString(0)` | Same as mode 0 |

The debug mode (2) shows:
- Generic IDs with `#` prefix for Generic, `?` for Unbound
- Argument names for functions
- Hidden generics prefixed with `-`
- Trait constraints
- Static kind markers

Sources: [codon/parser/ast/types/type.h:98-105](), [codon/parser/ast/types/class.cpp:232-334]()

---

