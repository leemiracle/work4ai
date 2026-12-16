<!-- source: DeepWiki mcp.deepwiki.com · repo dotnet/fsharp · page 4 FSharp.Core Library · fetched 2026-11-17 -->

# FSharp.Core Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/FSharp.Compiler.Service.Tests/SurfaceArea.fs](tests/FSharp.Compiler.Service.Tests/SurfaceArea.fs)
- [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Control/LazyType.fs](tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Control/LazyType.fs)
- [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Core/OptionModule.fs](tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Core/OptionModule.fs)
- [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs](tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs)
- [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs](tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs)
- [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModuleChecked.fs](tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModuleChecked.fs)
- [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModuleDynamic.fs](tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModuleDynamic.fs)
- [tests/FSharp.Core.UnitTests/LibraryTestFx.fs](tests/FSharp.Core.UnitTests/LibraryTestFx.fs)

</details>



## Purpose and Scope

The FSharp.Core library is the fundamental library that underpins all F# code. It contains the core types, functions, and modules that define the F# programming language's runtime behavior. This library implements F#'s functional programming model, providing essential constructs like discriminated unions, option types, computation expressions, and a rich set of higher-order functions.

This page provides an overview of the FSharp.Core library structure, its key components, and primary functionality. For more detailed information on specific Visual Studio F# tooling integration, see [Visual Studio Integration](#5) or for compiler-specific details, see [F# Compiler Core Architecture](#3).

## Library Overview

The FSharp.Core library serves several critical purposes in the F# ecosystem:

1. Provides the core types and functions that define F#'s type system
2. Implements F#'s functional programming patterns
3. Offers extensions to the .NET Base Class Library optimized for functional programming
4. Serves as the runtime support for F# language features

```mermaid
graph TD
    FSharpCore["FSharp.Core Library"] --> Core["Microsoft.FSharp.Core"]
    FSharpCore --> Collections["Microsoft.FSharp.Collections"]
    FSharpCore --> Control["Microsoft.FSharp.Control"]
    FSharpCore --> Linq["Microsoft.FSharp.Linq"]
    FSharpCore --> Reflection["Microsoft.FSharp.Reflection"]
    FSharpCore --> Quotations["Microsoft.FSharp.Quotations"]
    
    Core --> CoreTypes["Core Types"]
    Core --> OpsModule["Operators Module"]
    Core --> OptionMod["Option Module"]
    Core --> ValueOptionMod["ValueOption Module"]
    Core --> LangPrimitives["Language Primitives"]
    
    Collections --> SeqModule["Seq Module"]
    Collections --> ListModule["List Module"]
    Collections --> ArrayModule["Array Module"]
    Collections --> MapModule["Map Module"]
    Collections --> SetModule["Set Module"]
    
    Control --> AsyncModule["Async Module"]
    Control --> LazyType["Lazy<'T> Type"]
    Control --> EventModule["Event Module"]
    Control --> ObservableModule["Observable Module"]
```

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs](), [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Control/LazyType.fs](), [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Core/OptionModule.fs]()

## Key Namespaces

The library is organized into several key namespaces:

| Namespace | Purpose |
|-----------|---------|
| Microsoft.FSharp.Core | Core types, operators, and language primitives |
| Microsoft.FSharp.Collections | Collection types and modules (List, Seq, Array, Map, Set) |
| Microsoft.FSharp.Control | Concurrency and control flow (Async, Event, Observable) |
| Microsoft.FSharp.Quotations | Support for code quotations |
| Microsoft.FSharp.Reflection | Runtime reflection extensions for F# types |
| Microsoft.FSharp.Linq | Support for LINQ and expression trees |

## Microsoft.FSharp.Core Namespace

### Core Types

The Microsoft.FSharp.Core namespace defines fundamental types that are central to F# programming:

```mermaid
graph LR
    CoreTypes["Core Types"] --> OptionType["Option<'T>"]
    CoreTypes --> ValueOptionType["ValueOption<'T>"]
    CoreTypes --> FSharpFunc["FSharpFunc<'T,'U>"]
    CoreTypes --> Result["Result<'T,'TError>"]
    CoreTypes --> Unit["Unit"]
    CoreTypes --> Choice["Choice<...>"]
    CoreTypes --> Ref["ref<'T>"]
    CoreTypes --> TypedTags["Typed Tags\n(Structs, Unions)"]
```

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Core/OptionModule.fs]()

### Option and ValueOption Types

The `Option<'T>` and `ValueOption<'T>` types provide a way to represent values that might not exist, serving as a type-safe alternative to null references:

```mermaid
graph TD
    OptionTypes["Option Types"] --> Option["Option<'T>"]
    OptionTypes --> ValueOption["ValueOption<'T>"]
    
    Option --> Some["Some value"]
    Option --> None["None"]
    
    ValueOption --> ValueSome["ValueSome value"]
    ValueOption --> ValueNone["ValueNone"]
    
    Option --> OptionModule["Option Module"]
    ValueOption --> ValueOptionModule["ValueOption Module"]
    
    subgraph "Option Functions"
        OptionModule --> map["map: ('T -> 'U) -> 'T option -> 'U option"]
        OptionModule --> bind["bind: ('T -> 'U option) -> 'T option -> 'U option"]
        OptionModule --> filter["filter: ('T -> bool) -> 'T option -> 'T option"]
        OptionModule --> defaultValue["defaultValue: 'T -> 'T option -> 'T"]
        OptionModule --> ofObj["ofObj: 'T -> 'T option (when 'T: null)"]
    end
    
    subgraph "ValueOption Functions"
        ValueOptionModule --> vmap["map: ('T -> 'U) -> 'T voption -> 'U voption"]
        ValueOptionModule --> vbind["bind: ('T -> 'U voption) -> 'T voption -> 'U voption"]
        ValueOptionModule --> vfilter["filter: ('T -> bool) -> 'T voption -> 'T voption"]
        ValueOptionModule --> vdefaultValue["defaultValue: 'T -> 'T voption -> 'T"]
        ValueOptionModule --> vofObj["ofObj: 'T -> 'T voption (when 'T: null)"]
    end
```

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Core/OptionModule.fs:17-121](), [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Core/OptionModule.fs:227-264]()

The Option module provides a rich set of functions for working with optional values:

| Function | Purpose | Example |
|----------|---------|---------|
| map | Transform the value inside Some | `Option.map (fun x -> x * 2) (Some 3)` → `Some 6` |
| bind | Chain option-returning operations | `Option.bind (fun x -> if x > 0 then Some(x*2) else None) (Some 3)` → `Some 6` |
| filter | Keep option value if it satisfies a predicate | `Option.filter (fun x -> x > 5) (Some 3)` → `None` |
| defaultValue | Extract value or use default | `Option.defaultValue 0 (Some 3)` → `3` |
| defaultWith | Extract value or compute default | `Option.defaultWith (fun () -> costly()) (Some 3)` → `3` |
| orElse | Provide a fallback option | `Option.orElse (Some 5) None` → `Some 5` |
| ofObj/toObj | Convert between option and reference types | `Option.ofObj "hello"` → `Some "hello"` |
| flatten | Flatten a nested option | `Option.flatten (Some (Some 1))` → `Some 1` |
| contains | Check if option contains a value | `Option.contains 1 (Some 1)` → `true` |

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Core/OptionModule.fs:18-226]()

The ValueOption module provides an analogous set of functions for the ValueOption type, with the benefit of being based on a value type instead of a reference type, which can have performance benefits in certain scenarios.

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Core/OptionModule.fs:242-470]()

### Operators Module

The Operators module provides a wide range of operators and functions for common operations in F#. This module is automatically opened in F# code, making these functions available without qualification.

```mermaid
graph TD
    OperatorsModule["Operators Module"] --> BasicOps["Basic Operators"]
    OperatorsModule --> MathOps["Mathematical Operators"]
    OperatorsModule --> TypeConvOps["Type Conversion Operators"]
    OperatorsModule --> StringOps["String Operators"]
    OperatorsModule --> CompOps["Comparison Operators"]
    OperatorsModule --> CheckedModule["Checked Submodule"]
    
    BasicOps --> id["id: 'T -> 'T"]
    BasicOps --> ignore["ignore: 'T -> unit"]
    BasicOps --> fst["fst: 'T1 * 'T2 -> 'T1"]
    BasicOps --> snd["snd: 'T1 * 'T2 -> 'T2"]
    BasicOps --> refCell["ref: 'T -> 'T ref"]
    BasicOps --> locks["lock: 'T -> (unit -> 'U) -> 'U"]
    
    MathOps --> abs["abs: ^T -> ^T"]
    MathOps --> sin["sin: float -> float"]
    MathOps --> cos["cos: float -> float"]
    MathOps --> tan["tan: float -> float"]
    MathOps --> exp["exp: ^T -> ^T"]
    MathOps --> log["log: ^T -> ^T"]
    MathOps --> sqrt["sqrt: ^T -> ^T"]
    
    TypeConvOps --> int["int: ^T -> int"]
    TypeConvOps --> float["float: ^T -> float"]
    TypeConvOps --> string["string: ^T -> string"]
    TypeConvOps --> char["char: ^T -> char"]
    TypeConvOps --> byte["byte: ^T -> byte"]
    
    CheckedModule --> checkedInt["int: ^T -> int (checked)"]
    CheckedModule --> checkedByte["byte: ^T -> byte (checked)"]
    CheckedModule --> checkedArithmetic["Checked arithmetic operations"]
```

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs:20-692](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:36-1175](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModuleChecked.fs:12-330]()

#### Type Conversion Operators

The Operators module provides a comprehensive set of type conversion functions:

| Function | Purpose | Example |
|----------|---------|---------|
| int, int32 | Convert to Int32 | `int "42"` → `42` |
| int16 | Convert to Int16 | `int16 42` → `42s` |
| int64 | Convert to Int64 | `int64 42` → `42L` |
| float, double | Convert to Double | `float 42` → `42.0` |
| float32, single | Convert to Single | `float32 42` → `42.0f` |
| decimal | Convert to Decimal | `decimal 42` → `42M` |
| byte | Convert to Byte | `byte 42` → `42uy` |
| sbyte | Convert to SByte | `sbyte 42` → `42y` |
| char | Convert to Char | `char 65` → `'A'` |
| string | Convert to String | `string 42` → `"42"` |

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs:264-563](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:38-1129]()

#### Mathematical Functions

The module includes standard mathematical functions:

| Function | Purpose | Example |
|----------|---------|---------|
| abs | Absolute value | `abs -42` → `42` |
| sqrt | Square root | `sqrt 16.0` → `4.0` |
| sin, cos, tan | Trigonometric functions | `sin (Math.PI/2.0)` → `1.0` |
| log, log10 | Logarithmic functions | `log 2.718` → `1.0` |
| exp | Exponential function | `exp 1.0` → `2.718...` |
| ceil | Ceiling function | `ceil 3.14` → `4.0` |
| floor | Floor function | `floor 3.14` → `3.0` |
| round | Rounding function | `round 3.5` → `4.0` |
| pown | Power function | `pown 2.0 3` → `8.0` |

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule1.fs:174-590](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModule2.fs:296-603]()

#### Checked Arithmetic Submodule

The `Operators.Checked` submodule provides versions of arithmetic and conversion operations that check for overflow conditions and throw exceptions rather than silently wrapping around:

```csharp
// Regular (wrapping) arithmetic
let a = System.Int32.MaxValue + 1  // Results in Int32.MinValue (-2147483648)

// Checked arithmetic
open Microsoft.FSharp.Core.Operators.Checked
let b = System.Int32.MaxValue + 1  // Throws System.OverflowException
```

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModuleChecked.fs:12-329]()

### Runtime Support Types

FSharp.Core includes several types that provide runtime support for F# language features:

1. **FSharpFunc<'T,'U>** - Represents F# function values
2. **Lazy<'T>** - Supports lazy evaluation
3. **FSharpRef<'T>** - Represents mutable reference cells

#### Lazy<'T> Type

The `Lazy<'T>` type implements lazy evaluation, allowing computations to be deferred until their results are needed:

```mermaid
graph LR
    LazyType["Lazy<'T>"] --> Create["Create(fun () -> ...)"]
    LazyType --> CreateFromValue["CreateFromValue(value)"]
    LazyType --> Force["Force()"]
    LazyType --> Value["Value"]
    LazyType --> IsValueCreated["IsValueCreated"]
```

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Control/LazyType.fs:14-133]()

The Lazy<'T> type provides the following key operations:

| Operation | Purpose | Example |
|-----------|---------|---------|
| Create | Create a lazy computation | `Lazy.Create(fun () -> expensiveComputation())` |
| CreateFromValue | Create from pre-computed value | `Lazy.CreateFromValue(42)` |
| Force | Force evaluation and get value | `lazyValue.Force()` |
| Value | Get value (forces evaluation if needed) | `lazyValue.Value` |
| IsValueCreated | Check if value is already computed | `if not lazyValue.IsValueCreated then ...` |

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Control/LazyType.fs:16-102]()

## Dynamic Operators

FSharp.Core provides support for dynamic operations through the `LanguagePrimitives` module:

```mermaid
graph TD
    LangPrimitives["LanguagePrimitives"] --> ExplicitDynamic["ExplicitDynamic<'T,'U>"]
    LangPrimitives --> CheckedExplicitDynamic["CheckedExplicitDynamic<'T,'U>"]
    LangPrimitives --> EqualityDynamic["EqualityDynamic"]
    LangPrimitives --> InequalityDynamic["InequalityDynamic"]
```

These primitives enable dynamic type conversion and comparison, supporting F#'s statically resolved type parameters and operator overloading.

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModuleDynamic.fs:31-51](), [tests/FSharp.Core.UnitTests/FSharp.Core/OperatorsModuleDynamic.fs:1181-1194]()

## Best Practices

When working with FSharp.Core:

1. **Version Compatibility**: Be careful about FSharp.Core versioning in applications and libraries.
2. **Option Types**: Prefer options over null references for better type safety.
3. **Checked Arithmetic**: Use `Operators.Checked` when overflow is a concern.
4. **Higher-Order Functions**: Leverage the rich set of higher-order functions in collection modules.
5. **Lazy Evaluation**: Use `Lazy<'T>` for expensive computations that might not be needed.

## Performance Considerations

1. **ValueOption vs. Option**: Use `ValueOption<'T>` when working with large numbers of optional values to reduce GC pressure.
2. **Inline Functions**: Many FSharp.Core functions are marked `inline` to enable better performance through specialization.
3. **Tail Recursion**: Recursive functions in modules like List and Seq are often tail-recursive to avoid stack overflows.
4. **Lazy Initialization**: Be mindful of thread safety with lazy values; the built-in `Lazy<'T>` type is thread-safe by default.

Sources: [tests/FSharp.Core.UnitTests/FSharp.Core/Microsoft.FSharp.Core/OptionModule.fs:227-470]()

---

