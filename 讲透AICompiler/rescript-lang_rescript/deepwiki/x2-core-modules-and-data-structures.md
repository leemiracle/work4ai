<!-- source: DeepWiki mcp.deepwiki.com · repo rescript-lang/rescript · extra page Core Modules and Data Structures · fetched 2026-11-17 -->

# Core Modules and Data Structures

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



This document describes the core standard library modules provided by ReScript, including fundamental data structures like `Array`, `String`, `Dict`, `Option`, `Result`, `List`, and collection types like `Set`, `Map`, `WeakSet`, and `WeakMap`. These modules form the foundation of ReScript's standard library and provide type-safe wrappers around JavaScript primitives and built-in objects.

For information about JavaScript interop bindings (Console, DataView, RegExp), see [JavaScript Bindings](#2.4.2). For Belt data structures (functional data structures), see [Belt Data Structures](#2.4.3). For general standard library architecture, see [Standard Library](#2.4).

## Standard Library Module Organization

The ReScript standard library is distributed through the `@rescript/runtime` package. The core modules are organized into two output formats:

| Module Type | Purpose | Example Modules |
|-------------|---------|-----------------|
| Core Data Structures | Fundamental types and operations | `Array`, `String`, `Dict`, `Option`, `Result`, `List` |
| Collection Types | ES6+ collection wrappers | `Set`, `Map`, `WeakSet`, `WeakMap` |
| Type Helpers | Type manipulation utilities | `Null`, `Nullable`, `TypedArray` |
| Specialized Modules | Domain-specific functionality | `Iterator`, `BigInt`, `Bool`, `Float`, `Int` |

```mermaid
graph TB
    subgraph Runtime["@rescript/runtime Package"]
        StdlibCore["Stdlib Core Modules"]
        StdlibCollections["Collection Types"]
        StdlibHelpers["Type Helpers"]
        StdlibSpecial["Specialized Modules"]
    end
    
    subgraph CoreModules["Core Data Structures"]
        Array["Stdlib.Array"]
        String["Stdlib.String"]
        Dict["Stdlib.Dict"]
        Option["Stdlib.Option"]
        Result["Stdlib.Result"]
        List["Stdlib.List"]
    end
    
    subgraph Collections["Collection Types"]
        Set["Stdlib.Set"]
        Map["Stdlib.Map"]
        WeakSet["Stdlib.WeakSet"]
        WeakMap["Stdlib.WeakMap"]
    end
    
    subgraph TypeHelpers["Type Helpers"]
        Null["Stdlib.Null"]
        Nullable["Stdlib.Nullable"]
        TypedArray["Stdlib.TypedArray"]
    end
    
    subgraph Specialized["Specialized"]
        Iterator["Stdlib.Iterator"]
        BigInt["Stdlib.BigInt"]
        Bool["Stdlib.Bool"]
        Float["Stdlib.Float"]
        Int["Stdlib.Int"]
    end
    
    StdlibCore --> CoreModules
    StdlibCollections --> Collections
    StdlibHelpers --> TypeHelpers
    StdlibSpecial --> Specialized
    
    CoreModules --> JSOutput["JavaScript Output<br/>ES6 or CommonJS"]
    Collections --> JSOutput
    TypeHelpers --> JSOutput
    Specialized --> JSOutput
```

**Module Organization Diagram**

Sources: [package.json:81](), [CHANGELOG.md:285-286]()

## Array Module

The `Array` module provides operations for working with JavaScript arrays in a type-safe manner. All operations maintain immutability where appropriate and provide both safe and unsafe variants.

### Key Array Functions

| Category | Functions | Added/Changed |
|----------|-----------|---------------|
| Element Access | `get`, `getOrThrow`, `set`, `setOrThrow` | `getOrThrow`, `setOrThrow` added in v12.0.0-alpha.15 |
| Search | `findLast`, `findLastWithIndex`, `findLastIndex`, `findLastIndexWithIndex`, `findLastIndexOpt` | Added in v12.0.0-alpha.14 |
| Transformation | `filterMapWithIndex` | Added in v12.0.0-beta.11 |
| Predicates | `isEmpty` | Added in v12.0.0-beta.6 |

### Array Operation Pattern

```mermaid
graph LR
    Input["Array Input<br/>array&lt;'a&gt;"]
    
    subgraph Operations["Array Operations"]
        Safe["Safe Functions<br/>get, find, etc.<br/>Returns option&lt;'a&gt;"]
        Unsafe["OrThrow Functions<br/>getOrThrow, etc.<br/>Throws on error"]
        Transform["Transformations<br/>map, filter, etc.<br/>Returns array&lt;'b&gt;"]
    end
    
    SafeOutput["option&lt;'a&gt;"]
    UnsafeOutput["'a or throws"]
    TransformOutput["array&lt;'b&gt;"]
    
    Input --> Safe
    Input --> Unsafe
    Input --> Transform
    
    Safe --> SafeOutput
    Unsafe --> UnsafeOutput
    Transform --> TransformOutput
```

**Array Operation Pattern Diagram**

Sources: [CHANGELOG.md:238-239](), [CHANGELOG.md:348](), [CHANGELOG.md:526-532](), [CHANGELOG.md:570]()

## String Module

The `String` module provides string manipulation functions with careful attention to Unicode handling and JavaScript string semantics.

### String Module Changes

| Function | Behavior | Version |
|----------|----------|---------|
| `charCodeAt` | Returns `option<int>` instead of throwing | v12.0.0-beta.11 |
| `charCodeAtUnsafe` | Unsafe variant that may throw | v12.0.0-beta.11 |
| `capitalize` | Capitalizes first character | v12.0.0-beta.6 |
| `isEmpty` | Checks if string is empty | v12.0.0-beta.6 |
| `getSymbol`, `getSymbolUnsafe`, `setSymbol` | Removed from standard library | v12.0.0-alpha.15 |

Sources: [CHANGELOG.md:233-234](), [CHANGELOG.md:348](), [CHANGELOG.md:486](), [CHANGELOG.md:504]()

## Dict Module

The `Dict` module provides type-safe operations for working with JavaScript objects as dictionaries (key-value maps).

### Dict Operations

| Function | Purpose | Version Added |
|----------|---------|---------------|
| `size` | Returns number of keys | v12.0.0-beta.6 |
| `isEmpty` | Checks if dictionary has no keys | v12.0.0-beta.6 |

Sources: [CHANGELOG.md:348]()

## Option and Result Types

The `Option` and `Result` types are fundamental to ReScript's error handling and null safety strategy.

### Naming Convention Change: Exn → OrThrow

Starting in v12.0.0-alpha.14, functions ending with `Exn` were renamed to end with `OrThrow` to better reflect their behavior:

```mermaid
graph LR
    subgraph OldNaming["Old Naming (Deprecated)"]
        OptionGetExn["Option.getExn"]
        ResultGetExn["Result.getExn"]
        ListGetExn["List.getExn"]
        NullGetExn["Null.getExn"]
        NullableGetExn["Nullable.getExn"]
    end
    
    subgraph NewNaming["New Naming (v12.0.0+)"]
        OptionGetOrThrow["Option.getOrThrow"]
        ResultGetOrThrow["Result.getOrThrow"]
        ListGetOrThrow["List.getOrThrow"]
        NullGetOrThrow["Null.getOrThrow"]
        NullableGetOrThrow["Nullable.getOrThrow"]
    end
    
    OptionGetExn -.->|"Deprecated"| OptionGetOrThrow
    ResultGetExn -.->|"Deprecated"| ResultGetOrThrow
    ListGetExn -.->|"Deprecated"| ListGetOrThrow
    NullGetExn -.->|"Deprecated"| NullGetOrThrow
    NullableGetExn -.->|"Deprecated"| NullableGetOrThrow
```

**Exn to OrThrow Migration Diagram**

Sources: [CHANGELOG.md:551-565](), [CHANGELOG.md:550-565]()

### Option Module

The `Option` module provides operations for working with optional values (`option<'a>`), which represent values that may or may not be present.

| Function | Purpose |
|----------|---------|
| `getOrThrow` (formerly `getExn`) | Extracts value or throws error |

Sources: [CHANGELOG.md:558]()

### Result Module

The `Result` module provides operations for working with `result<'ok, 'error>` types, representing computations that may succeed or fail.

| Function | Purpose | Version |
|----------|---------|---------|
| `getOrThrow` | Extracts Ok value or throws JS error | Changed in v12.0.0-beta.3 |
| `equal` | Compares results with error comparison function | v12.0.0-beta.14 |
| `compare` | Compares results with error comparison function | v12.0.0-beta.14 |
| `mapOkAsync` | Maps Ok value asynchronously | v12.0.0-beta.12 |
| `mapErrorAsync` | Maps Error value asynchronously | v12.0.0-beta.12 |
| `flatMapOkAsync` | Flat maps Ok value asynchronously | v12.0.0-beta.12 |
| `flatMapErrorAsync` | Flat maps Error value asynchronously | v12.0.0-beta.12 |

**Breaking Change in v12.0.0-beta.3**: `Result.getOrThrow` now throws a JavaScript error instead of a ReScript `Not_found` exception. An optional `message` argument can be provided to customize the error message.

Sources: [CHANGELOG.md:407-408](), [CHANGELOG.md:412](), [CHANGELOG.md:175-176](), [CHANGELOG.md:217]()

### Result Async Operations

```mermaid
graph TB
    Result["result&lt;'ok, 'error&gt;"]
    
    subgraph AsyncOps["Async Result Operations"]
        MapOkAsync["mapOkAsync<br/>('ok => promise&lt;'b&gt;)"]
        MapErrorAsync["mapErrorAsync<br/>('error => promise&lt;'e&gt;)"]
        FlatMapOkAsync["flatMapOkAsync<br/>('ok => promise&lt;result&lt;'b, 'error&gt;&gt;)"]
        FlatMapErrorAsync["flatMapErrorAsync<br/>('error => promise&lt;result&lt;'ok, 'e&gt;&gt;)"]
    end
    
    Result --> MapOkAsync
    Result --> MapErrorAsync
    Result --> FlatMapOkAsync
    Result --> FlatMapErrorAsync
    
    MapOkAsync --> ResultB["promise&lt;result&lt;'b, 'error&gt;&gt;"]
    MapErrorAsync --> ResultE["promise&lt;result&lt;'ok, 'e&gt;&gt;"]
    FlatMapOkAsync --> ResultB
    FlatMapErrorAsync --> ResultE
```

**Result Async Operations Diagram**

Sources: [CHANGELOG.md:217]()

## List Module

The `List` module provides operations for immutable linked lists.

### List Functions

| Function | Purpose |
|----------|---------|
| `getOrThrow` (formerly `getExn`) | Gets element at index or throws |
| `tailOrThrow` (formerly `tailExn`) | Gets tail of list or throws |
| `headOrThrow` (formerly `headExn`) | Gets head of list or throws |

Sources: [CHANGELOG.md:561-563]()

## Collection Types: Set, Map, WeakSet, WeakMap

ReScript v12.1.0 added support for ES6 collection types with `@unboxed` attribute support, enabling efficient JavaScript interop.

```mermaid
graph TB
    subgraph StrongCollections["Strong Reference Collections"]
        Set["Stdlib.Set<br/>ES6 Set wrapper"]
        Map["Stdlib.Map<br/>ES6 Map wrapper"]
    end
    
    subgraph WeakCollections["Weak Reference Collections"]
        WeakSet["Stdlib.WeakSet<br/>ES6 WeakSet wrapper"]
        WeakMap["Stdlib.WeakMap<br/>ES6 WeakMap wrapper"]
    end
    
    subgraph Operations["Common Operations"]
        IsEmpty["isEmpty()<br/>Check if empty"]
        Size["size()<br/>Get count"]
        Add["add/set()<br/>Insert element"]
        Has["has()<br/>Check membership"]
        Delete["delete()<br/>Remove element"]
    end
    
    Set --> IsEmpty
    Map --> IsEmpty
    Set --> Size
    Map --> Size
    Set --> Add
    Map --> Add
    Set --> Has
    Map --> Has
    WeakSet --> Has
    WeakMap --> Has
    Set --> Delete
    Map --> Delete
    WeakSet --> Delete
    WeakMap --> Delete
    
    JSSet["JavaScript Set"]
    JSMap["JavaScript Map"]
    JSWeakSet["JavaScript WeakSet"]
    JSWeakMap["JavaScript WeakMap"]
    
    Set -.->|"Compiles to"| JSSet
    Map -.->|"Compiles to"| JSMap
    WeakSet -.->|"Compiles to"| JSWeakSet
    WeakMap -.->|"Compiles to"| JSWeakMap
```

**Collection Types Module Diagram**

### Set and Map Module

| Function | Purpose | Version |
|----------|---------|---------|
| `isEmpty` | Checks if collection has no elements | v12.0.0-beta.6 |

### Unboxed Support

The `@unboxed` attribute allows these collection types to be represented directly as JavaScript values without wrapper objects, improving performance and interop:

Sources: [CHANGELOG.md:35](), [CHANGELOG.md:348]()

## Type Helper Modules

### Null and Nullable Modules

These modules provide safe handling of JavaScript `null` and `undefined` values.

| Module | Type | Functions |
|--------|------|-----------|
| `Null` | `Stdlib.null<'a>` | `getOrThrow` (formerly `getExn`) |
| `Nullable` | `Stdlib.nullable<'a>` | `getOrThrow` (formerly `getExn`) |

Sources: [CHANGELOG.md:559-560]()

### TypedArray Module

The `TypedArray` module provides bindings for JavaScript typed arrays with `@unboxed` support for `ArrayBuffer` and typed array types (added in v12.0.0-beta.9).

Sources: [CHANGELOG.md:290]()

## Specialized Numeric and Boolean Modules

### Int Module

The `Int` module provides operations on integer values.

**Breaking Change in v13.0.0-alpha.1**: `Int.fromString` now uses stricter number parsing without explicit radix argument, but supports hexadecimal, binary, and exponential notation parsing.

Sources: [CHANGELOG.md:17]()

### Float Module

The `Float` module provides operations on floating-point values.

**Breaking Change in v13.0.0-alpha.1**: `Float.fromString` uses stricter number parsing.

| Function | Purpose | Version |
|----------|---------|---------|
| `isNaN` | Uses `Number.isNaN` instead of global `isNaN` | v12.0.0-beta.11 |

Sources: [CHANGELOG.md:17](), [CHANGELOG.md:250]()

### BigInt Module

The `BigInt` module provides operations for arbitrary-precision integers.

| Function | Behavior | Version |
|----------|----------|---------|
| `fromStringOrThrow` (formerly `fromStringExn`) | Parses string or throws | v12.0.0-alpha.14 |
| `fromFloat` | Returns `option<bigint>` instead of throwing | v12.0.0-alpha.13 |
| `fromFloatOrThrow` | New function that throws on decimal values | v12.0.0-alpha.13 |

Sources: [CHANGELOG.md:553](), [CHANGELOG.md:556](), [CHANGELOG.md:614]()

### Bool Module

| Function | Behavior |
|----------|----------|
| `fromStringOrThrow` (formerly `fromStringExn`) | Parses string or throws |

Sources: [CHANGELOG.md:552]()

## Bitwise Operators

ReScript v12.0.0-alpha.13 added native bitwise operators for `int` and `bigint` types:

| Operator | Purpose | Version |
|----------|---------|---------|
| `<<`, `>>`, `>>>` | Shift operators | v12.0.0-alpha.13 |
| `&&&` (formerly `&`) | Bitwise AND | v12.0.0-alpha.13, syntax changed v12.0.0-rc.2 |
| `~~~` (formerly `~`) | Bitwise NOT | v12.0.0-alpha.13, syntax changed v12.0.0-rc.2 |
| `^^^` | Bitwise XOR | v12.0.0-rc.2 |
| `|||` | Bitwise OR | v12.0.0-rc.2 |

**Breaking Change in v12.0.0-rc.2**: Binary operators replaced with F#-style operators (`~~~`, `^^^`, `&&&`, `|||`).

Sources: [CHANGELOG.md:618-620](), [CHANGELOG.md:147]()

## Iterator Module

The `Iterator` module provides bindings to ES6 iterator protocol and `Iterator.prototype` methods.

**Breaking Change in v12.0.0-alpha.14**: `Iterator.forEach` now emits `Iterator.prototype.forEach` call.

Sources: [CHANGELOG.md:550](), [CHANGELOG.md:573]()

## Belt Compatibility

For Belt module users, `OrThrow` aliases have been added for functions ending with `Exn`:

| Belt Module | Aliases Added | Version |
|-------------|---------------|---------|
| `Belt.Array` | `getOrThrow`, `setOrThrow` | v12.0.0-alpha.15 |
| `Belt.Map` | `getOrThrow` | v12.0.0-alpha.15 |
| `Belt.MutableMap` | `getOrThrow` | v12.0.0-alpha.15 |
| `Belt.Set` | `getOrThrow` | v12.0.0-alpha.15 |
| `Belt.MutableSet` | `getOrThrow` | v12.0.0-alpha.15 |
| `Belt.List` | `getOrThrow`, `tailOrThrow`, `headOrThrow` | v12.0.0-alpha.15 |
| `Belt.MutableQueue` | `peekOrThrow`, `popOrThrow` | v12.0.0-alpha.15 |
| `Belt.Option` | `getOrThrow` | v12.0.0-alpha.15 |
| `Belt.Result` | `getOrThrow` | v12.0.0-alpha.15 |

Sources: [CHANGELOG.md:526-540]()

## Runtime Package Structure

```mermaid
graph TB
    MainPackage["rescript package"]
    RuntimePackage["@rescript/runtime package"]
    
    subgraph RuntimeContents["Runtime Package Contents"]
        ES6Output["lib/es6/<br/>ES6 module output"]
        JSOutput["lib/js/<br/>CommonJS output"]
    end
    
    subgraph StdlibModules["Standard Library Modules"]
        CoreMods["Core Modules<br/>(Array, String, Dict, etc.)"]
        Collections["Collections<br/>(Set, Map, etc.)"]
        TypeHelpers["Type Helpers<br/>(Null, Nullable, etc.)"]
        Specialized["Specialized<br/>(Int, Float, BigInt, etc.)"]
    end
    
    MainPackage -->|"depends on"| RuntimePackage
    RuntimePackage --> RuntimeContents
    
    CoreMods --> ES6Output
    CoreMods --> JSOutput
    Collections --> ES6Output
    Collections --> JSOutput
    TypeHelpers --> ES6Output
    TypeHelpers --> JSOutput
    Specialized --> ES6Output
    Specialized --> JSOutput
```

**Runtime Package Structure Diagram**

The standard library is distributed via the `@rescript/runtime` package, which is a dependency of the main `rescript` package. JavaScript output is generated in both ES6 (`lib/es6/`) and CommonJS (`lib/js/`) formats.

Sources: [package.json:81](), [package.json:72-74](), [CHANGELOG.md:285-286]()

---

