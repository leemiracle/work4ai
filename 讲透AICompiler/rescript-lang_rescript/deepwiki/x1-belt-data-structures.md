<!-- source: DeepWiki mcp.deepwiki.com · repo rescript-lang/rescript · extra page Belt Data Structures · fetched 2026-11-17 -->

# Belt Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [compiler/common/bs_version.ml](compiler/common/bs_version.ml)
- [package.json](package.json)
- [packages/@rescript/darwin-arm64/package.json](packages/@rescript/darwin-arm64/package.json)
- [packages/@rescript/darwin-x64/package.json](packages/@rescript/darwin-x64/package.json)
- [packages/@rescript/linux-arm64/package.json](packages/@rescript/linux-arm64/package.json)
- [packages/@rescript/linux-x64/package.json](packages/@rescript/linux-x64/package.json)
- [packages/@rescript/win32-x64/package.json](packages/@rescript/win32-x64/package.json)
- [rewatch/Cargo.lock](rewatch/Cargo.lock)
- [rewatch/Cargo.toml](rewatch/Cargo.toml)
- [yarn.config.cjs](yarn.config.cjs)

</details>



This document covers the Belt standard library modules for functional data structures in ReScript. Belt provides immutable and mutable collection types with consistent APIs and comparator-based customization.

For information about core standard library modules, see page 2.4.1. For JavaScript interoperability bindings, see page 2.4.2.

## Overview of Belt

Belt is a namespace within the ReScript standard library that provides functional data structures and utilities. The library includes tree-based collections (`Belt.Map`, `Belt.Set`), hash-based collections (`Belt.HashMap`, `Belt.HashSet`), linked lists (`Belt.List`), mutable queues and stacks, and utility modules for working with options and results.

The Belt namespace organizes the following categories of modules:

1. **Immutable Collections**: `Belt.Map`, `Belt.Set`, `Belt.HashMap`, `Belt.HashSet`, `Belt.List`
2. **Mutable Collections**: `Belt.MutableMap`, `Belt.MutableSet`, `Belt.MutableQueue`, `Belt.MutableStack`
3. **Array Utilities**: `Belt.Array`
4. **Option/Result Utilities**: `Belt.Option`, `Belt.Result`
5. **Comparator System**: `Belt.Id` for custom ordering

Sources: [CHANGELOG.md:526-540]()

## Belt Module Organization

The following diagram shows the structure of Belt modules within the ReScript standard library:

```mermaid
graph TD
    Belt["Belt Namespace"] --> ImmutableColl["Immutable Collections"]
    Belt --> MutableColl["Mutable Collections"]
    Belt --> Utilities["Utility Modules"]
    
    ImmutableColl --> BeltMap["Belt.Map<br/>(tree-based)"]
    ImmutableColl --> BeltSet["Belt.Set<br/>(tree-based)"]
    ImmutableColl --> BeltHashMap["Belt.HashMap<br/>(hash-based)"]
    ImmutableColl --> BeltHashSet["Belt.HashSet<br/>(hash-based)"]
    ImmutableColl --> BeltList["Belt.List<br/>(linked list)"]
    
    MutableColl --> BeltMutableMap["Belt.MutableMap"]
    MutableColl --> BeltMutableSet["Belt.MutableSet"]
    MutableColl --> BeltMutableQueue["Belt.MutableQueue"]
    MutableColl --> BeltMutableStack["Belt.MutableStack"]
    
    Utilities --> BeltArray["Belt.Array"]
    Utilities --> BeltOption["Belt.Option"]
    Utilities --> BeltResult["Belt.Result"]
    Utilities --> BeltId["Belt.Id<br/>(comparator system)"]
```

Sources: [CHANGELOG.md:526-540]()

## Belt and the Standard Library in ReScript 12

In ReScript 12, the standard library was reorganized, extracting runtime files to the separate `@rescript/runtime` package. Belt remains available as a namespace for functional data structures with comparator-based collections, while the core standard library provides simpler data structures in the `Stdlib` namespace (like `Array`, `Dict`, `Option`, `Result`).

The relationship between Belt and the core standard library:

```mermaid
graph TD
    RuntimePkg["@rescript/runtime<br/>(extracted in v12)"]
    StdlibCore["Core Stdlib Modules<br/>(Array, Dict, Option, Result)"]
    BeltNamespace["Belt Namespace<br/>(functional data structures)"]
    
    RuntimePkg --> StdlibCore
    RuntimePkg --> BeltNamespace
    
    StdlibCore --> SimpleCollections["Simple collections<br/>without comparators"]
    BeltNamespace --> AdvancedCollections["Tree/hash collections<br/>with comparators"]
```

Key distinction: Core `Stdlib` modules like `Array` and `Dict` provide simpler APIs without requiring comparators, while Belt modules like `Belt.Map` and `Belt.Set` use the `Belt.Id` comparator system for custom ordering.

Sources: [CHANGELOG.md:285-287](), [package.json:81-82]()

## Belt Data Structure Modules

### Tree-Based Collections

Belt provides tree-based map and set implementations with comparator-based ordering:

| Module | Type | Key Operations |
|--------|------|----------------|
| `Belt.Map` | Immutable tree-based map | `make`, `set`, `get`, `remove`, `has`, `isEmpty` |
| `Belt.MutableMap` | Mutable tree-based map | `make`, `set`, `get`, `remove`, `has`, `isEmpty`, `clear` |
| `Belt.Set` | Immutable tree-based set | `make`, `add`, `remove`, `has`, `isEmpty`, `union`, `intersect` |
| `Belt.MutableSet` | Mutable tree-based set | `make`, `add`, `remove`, `has`, `isEmpty`, `clear` |

All tree-based collections require a comparator module (see Belt.Id below). Common specialized modules include `Belt.Map.String`, `Belt.Map.Int`, `Belt.Set.String`, and `Belt.Set.Int`.

Sources: [CHANGELOG.md:526-540]()

### Hash-Based Collections

Hash-based collections use hashing for O(1) average-case operations:

| Module | Type | Key Operations |
|--------|------|----------------|
| `Belt.HashMap` | Immutable hash-based map | `make`, `set`, `get`, `remove`, `has` |
| `Belt.HashSet` | Immutable hash-based set | `make`, `add`, `remove`, `has`, `isEmpty` |

Hash-based collections require both a hash function and equality function via the `Belt.Id` system.

Sources: [CHANGELOG.md:526-540]()

### List Operations

`Belt.List` provides operations on immutable singly-linked lists:

| Module | Type | Key Operations |
|--------|------|----------------|
| `Belt.List` | Immutable linked list | `head`, `tail`, `add`, `concat`, `map`, `reduce`, `reverse` |

Notable functions: `headOrThrow`, `tailOrThrow`, `getOrThrow` (throw instead of returning option).

Sources: [CHANGELOG.md:526-540](), [CHANGELOG.md:561-563]()

### Array Utilities

`Belt.Array` provides functional operations on JavaScript arrays:

| Module | Type | Notable Functions |
|--------|------|-------------------|
| `Belt.Array` | Array utilities | `getOrThrow`, `setOrThrow`, `map`, `reduce`, `concat`, `slice`, `reverse` |

These operate on standard JavaScript arrays but provide a functional API with options and error handling.

Sources: [CHANGELOG.md:526-540](), [CHANGELOG.md:527-528]()

### Mutable Collections

Belt provides mutable queue and stack implementations:

| Module | Type | Key Operations |
|--------|------|----------------|
| `Belt.MutableQueue` | Mutable FIFO queue | `make`, `add`, `popOrThrow`, `peekOrThrow`, `isEmpty`, `clear` |
| `Belt.MutableStack` | Mutable LIFO stack | `make`, `push`, `pop`, `top`, `isEmpty`, `clear` |

These are efficient mutable data structures for imperative algorithms.

Sources: [CHANGELOG.md:526-540](), [CHANGELOG.md:535-537]()

## API Evolution: Exn to OrThrow Renaming

Starting in ReScript 12.0.0-alpha.14, Belt functions that throw exceptions were renamed from the `Exn` suffix to `OrThrow` for clearer intent. The old names remain available but are deprecated.

### Function Renaming Table

The following table documents the renamed functions across Belt modules:

| Module | Old Function Name | New Function Name | Status |
|--------|-------------------|-------------------|--------|
| `Belt.Array` | `getExn` | `getOrThrow` | Deprecated → Active |
| `Belt.Array` | `setExn` | `setOrThrow` | Deprecated → Active |
| `Belt.Map` | `getExn` | `getOrThrow` | Deprecated → Active |
| `Belt.MutableMap` | `getExn` | `getOrThrow` | Deprecated → Active |
| `Belt.Set` | `getExn` | `getOrThrow` | Deprecated → Active |
| `Belt.MutableSet` | `getExn` | `getOrThrow` | Deprecated → Active |
| `Belt.List` | `getExn` | `getOrThrow` | Deprecated → Active |
| `Belt.List` | `tailExn` | `tailOrThrow` | Deprecated → Active |
| `Belt.List` | `headExn` | `headOrThrow` | Deprecated → Active |
| `Belt.MutableQueue` | `peekExn` | `peekOrThrow` | Deprecated → Active |
| `Belt.MutableQueue` | `popExn` | `popOrThrow` | Deprecated → Active |
| `Belt.Option` | `getExn` | `getOrThrow` | Deprecated → Active |
| `Belt.Result` | `getExn` | `getOrThrow` | Deprecated → Active |

These changes were introduced in version 12.0.0-alpha.14 and documented in the changelog. The deprecated functions remain functional but should be migrated to the new names.

Sources: [CHANGELOG.md:551-565](), [CHANGELOG.md:526-540]()

## Belt.Id Comparator System

The `Belt.Id` module provides the comparator system for Belt's tree-based and hash-based collections. Comparators define how to order and compare elements, enabling custom sorting and equality semantics.

### Comparator Interface and Built-in Implementations

The following diagram shows how comparators work within Belt collections:

```mermaid
graph TD
    BeltId["Belt.Id module"] --> Comparable["Belt.Id.Comparable<br/>interface"]
    BeltId --> Hashable["Belt.Id.Hashable<br/>interface"]
    
    Comparable --> CmpFn["cmp function<br/>(a, b) => int"]
    Hashable --> HashFn["hash function<br/>(a) => int"]
    Hashable --> EqFn["eq function<br/>(a, b) => bool"]
    
    BuiltIn["Built-in comparators"] --> StringCmp["Belt.Id.String"]
    BuiltIn --> IntCmp["Belt.Id.Int"]
    BuiltIn --> FloatCmp["Belt.Id.Float"]
    
    StringCmp --> Comparable
    IntCmp --> Comparable
    FloatCmp --> Comparable
    
    Usage["Collection Creation"] --> MapMake["Belt.Map.make(~id=...)"]
    Usage --> SetMake["Belt.Set.make(~id=...)"]
    Usage --> HashMapMake["Belt.HashMap.make(~hintSize, ~id=...)"]
    
    MapMake --> Comparable
    SetMake --> Comparable
    HashMapMake --> Hashable
```

### Specialized Collection Modules

Belt provides specialized modules for common types that pre-apply comparators:

| Module | Comparator | Description |
|--------|------------|-------------|
| `Belt.Map.String` | `Belt.Id.String` | Map with string keys |
| `Belt.Map.Int` | `Belt.Id.Int` | Map with integer keys |
| `Belt.Set.String` | `Belt.Id.String` | Set with string elements |
| `Belt.Set.Int` | `Belt.Id.Int` | Set with integer elements |

These modules avoid the need to explicitly pass comparators when using common types.

Sources: [CHANGELOG.md:526-540]()

## Belt.Option and Belt.Result Utilities

The `Belt.Option` and `Belt.Result` modules provide functional utilities for working with optional values and error handling.

### Belt.Option Module

The `Belt.Option` module operates on the `option<'a>` type (representing `Some(value)` or `None`):

| Function | Type Signature | Description |
|----------|----------------|-------------|
| `getOrThrow` | `option<'a> => 'a` | Extract value or throw exception |
| `getWithDefault` | `(option<'a>, 'a) => 'a` | Extract value or return default |
| `map` | `(option<'a>, 'a => 'b) => option<'b>` | Transform value inside option |
| `flatMap` | `(option<'a>, 'a => option<'b>) => option<'b>` | Chain option-returning functions |
| `isSome` | `option<'a> => bool` | Check if value is present |
| `isNone` | `option<'a> => bool` | Check if value is absent |

The `getOrThrow` function was renamed from `getExn` in ReScript 12.0.0-alpha.14.

Sources: [CHANGELOG.md:557-558]()

### Belt.Result Module

The `Belt.Result` module operates on the `result<'a, 'e>` type (representing `Ok(value)` or `Error(error)`):

| Function | Type Signature | Description |
|----------|----------------|-------------|
| `getOrThrow` | `result<'a, 'e> => 'a` | Extract Ok value or throw Error |
| `getWithDefault` | `(result<'a, 'e>, 'a) => 'a` | Extract Ok value or return default |
| `map` | `(result<'a, 'e>, 'a => 'b) => result<'b, 'e>` | Transform Ok value |
| `mapError` | `(result<'a, 'e>, 'e => 'f) => result<'a, 'f>` | Transform Error value |
| `flatMap` | `(result<'a, 'e>, 'a => result<'b, 'e>) => result<'b, 'e>` | Chain result-returning functions |
| `isOk` | `result<'a, 'e> => bool` | Check if result is Ok |
| `isError` | `result<'a, 'e> => bool` | Check if result is Error |

The `getOrThrow` function was renamed from `getExn` in ReScript 12.0.0-alpha.14. In ReScript 12.0.0-beta.3, the behavior changed to throw a JavaScript error instead of a ReScript exception.

Sources: [CHANGELOG.md:539-540](), [CHANGELOG.md:407-408]()

## Performance Characteristics

Belt data structures provide different performance trade-offs based on their underlying implementation:

| Data Structure | Implementation | Lookup | Insertion | Deletion | Use Case |
|----------------|----------------|--------|-----------|----------|----------|
| `Belt.Map` | Balanced tree | O(log n) | O(log n) | O(log n) | Ordered keys, range queries |
| `Belt.HashMap` | Hash table | O(1) avg | O(1) avg | O(1) avg | Fast lookup, no ordering |
| `Belt.Set` | Balanced tree | O(log n) | O(log n) | O(log n) | Ordered elements, set operations |
| `Belt.HashSet` | Hash table | O(1) avg | O(1) avg | O(1) avg | Fast membership tests |
| `Belt.Array` | JavaScript array | O(1) | O(n) worst | O(n) worst | Random access, index-based |
| `Belt.List` | Linked list | O(n) | O(1) head | O(1) head | Immutable prepend, recursion |
| `Belt.MutableQueue` | Circular buffer | O(1) | O(1) | O(1) | FIFO operations |
| `Belt.MutableStack` | Array-based | O(1) | O(1) amortized | O(1) | LIFO operations |

Tree-based structures maintain elements in sorted order and support efficient range queries. Hash-based structures provide faster average-case performance but require good hash functions.

Sources: [CHANGELOG.md:526-540]()

## Belt Collections in Code

### Tree-Based Map Operations

Belt maps require a comparator to be provided at creation. The specialized `Belt.Map.String` and `Belt.Map.Int` modules have pre-configured comparators:

```text
// Using Belt.Map.String (pre-configured for string keys)
let map = Belt.Map.String.empty
let map = map->Belt.Map.String.set("key1", "value1")
let map = map->Belt.Map.String.set("key2", "value2")

// Safe access returns option<'a>
switch map->Belt.Map.String.get("key1") {
| Some(value) => Console.log(value)
| None => Console.log("Key not found")
}

// Direct access throws on missing key
let value = map->Belt.Map.String.getOrThrow("key1")
```

For custom types, create a comparator module and use `Belt.Map.make`:

```text
module MyComparator = Belt.Id.MakeComparable({
  type t = myCustomType
  let cmp = (a, b) => // custom comparison logic
})

let customMap = Belt.Map.make(~id=module(MyComparator))
```

Sources: [CHANGELOG.md:526-540]()

### Hash-Based Collections

Hash-based collections use the `Belt.Id.Hashable` interface:

```text
let hashMap = Belt.HashMap.make(~hintSize=10, ~id=module(Belt.Id.String))
hashMap->Belt.HashMap.set("key", "value")

let value = hashMap->Belt.HashMap.get("key") // option<string>
```

### List Operations

`Belt.List` provides immutable linked list operations:

```text
let list = Belt.List.fromArray([1, 2, 3, 4, 5])

// Head and tail operations (throw if empty)
let first = list->Belt.List.headOrThrow
let rest = list->Belt.List.tailOrThrow

// Safe head access
let maybeFirst = list->Belt.List.head // option<int>

// Common list operations
let doubled = list->Belt.List.map(x => x * 2)
let sum = list->Belt.List.reduce(0, (acc, x) => acc + x)
```

Sources: [CHANGELOG.md:561-563]()

### Mutable Queue Operations

`Belt.MutableQueue` provides FIFO queue operations:

```text
let queue = Belt.MutableQueue.make()
queue->Belt.MutableQueue.add(1)
queue->Belt.MutableQueue.add(2)

let first = queue->Belt.MutableQueue.popOrThrow // 1
let next = queue->Belt.MutableQueue.peekOrThrow // 2 (doesn't remove)
```

Sources: [CHANGELOG.md:535-537]()

## Integration with the Standard Library

In ReScript 12, Belt is now part of the unified standard library. This means that many Belt functions are available directly from the core modules, and Belt itself is maintained for backward compatibility.

```mermaid
graph TD
    subgraph "ReScript 12 Standard Library"
        A["@rescript/std"] --> B["Core Modules"]
        A --> C["Belt (Compatibility)"]
        A --> D["Js (JavaScript Bindings)"]
    end
    
    subgraph "Core Modules"
        B --> E["Array"]
        B --> F["Dict"]
        B --> G["Option"]
        B --> H["Result"]
        B --> I["Map/Set"]
    end
    
    subgraph "Belt Modules"
        C --> J["Belt.Array"]
        C --> K["Belt.Map/Belt.Set"]
        C --> L["Belt.Option/Belt.Result"]
        C --> M["Belt.List"]
        C --> N["Belt.MutableQueue/Belt.MutableStack"]
    end
    
    J -.-> E
    K -.-> I
    L -.-> G
    L -.-> H
```

Sources: CHANGELOG.md, packages/std/package.json

## Conclusion

Belt data structures provide a comprehensive set of tools for functional programming in ReScript. With the unification of the standard library in ReScript 12, these data structures are now more tightly integrated with the core language, while maintaining backward compatibility through the Belt namespace.

The library offers both immutable and mutable variants of common data structures, with a focus on type safety and performance. The recent renaming of functions from `Exn` to `OrThrow` reflects the project's commitment to aligning with JavaScript conventions while maintaining the functional programming paradigm that ReScript is known for.

---

