<!-- source: DeepWiki mcp.deepwiki.com · repo rescript-lang/rescript · extra page JavaScript Bindings · fetched 2026-11-17 -->

# JavaScript Bindings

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



## Purpose and Scope

This document covers the ReScript standard library modules that provide type-safe bindings to JavaScript's built-in objects and APIs. These bindings enable ReScript code to interface with native JavaScript functionality while maintaining type safety.

This page focuses specifically on bindings to JavaScript runtime APIs such as `Console`, `DataView`, `RegExp`, and the built-in `in` operator. For information about ReScript's own data structures (Array, String, Dict, etc.), see [Core Modules and Data Structures](#2.4.1). For documentation on how external declarations and FFI attributes work, see [External Declarations and JS Interop](#3.5).

## Architecture Overview

JavaScript bindings in ReScript are implemented as standard library modules that declare external functions with appropriate type signatures. These modules bridge the gap between ReScript's type system and JavaScript's runtime APIs.

### Binding Strategy

```mermaid
graph LR
    subgraph "ReScript Code"
        UserCode["User Application Code"]
        StdlibModule["Stdlib Module<br/>(e.g., RegExp, Console)"]
    end
    
    subgraph "Type System"
        TypeDef["Type Definitions<br/>(e.g., RegExp.t)"]
        ExtDecl["External Declarations<br/>(@val, @send, @new)"]
    end
    
    subgraph "JavaScript Runtime"
        JSGlobal["Global Objects<br/>(RegExp, console, etc.)"]
        JSConstructor["Constructors & Methods"]
    end
    
    UserCode --> StdlibModule
    StdlibModule --> TypeDef
    StdlibModule --> ExtDecl
    ExtDecl --> JSGlobal
    ExtDecl --> JSConstructor
```

**Relationship Between Bindings and JavaScript Runtime**

Sources: Based on standard library architecture patterns and [CHANGELOG.md:216](), [CHANGELOG.md:413](), [CHANGELOG.md:569]()

The bindings leverage ReScript's external declaration system to map ReScript function calls directly to JavaScript API calls. The compiler generates JavaScript code that invokes the native APIs without runtime overhead.

## Console Module

The `Console` module provides bindings to JavaScript's global `console` object, enabling logging and debugging functionality.

### Core Console Functions

The module exposes standard console methods as external functions:

| Function | JavaScript Equivalent | Description |
|----------|----------------------|-------------|
| `Console.log` | `console.log()` | Output general information |
| `Console.error` | `console.error()` | Output error messages |
| `Console.warn` | `console.warn()` | Output warning messages |
| `Console.info` | `console.info()` | Output informational messages |
| `Console.debug` | `console.debug()` | Output debug-level messages |
| `Console.trace` | `console.trace()` | Output stack trace |

### Enhanced Console Features

The `Console.dir` function received an enhancement to accept an options argument:

```mermaid
graph TB
    ConsoleDir["Console.dir"]
    Options["options argument"]
    JSDir["console.dir(obj, options)"]
    
    ConsoleDir --> Options
    ConsoleDir --> JSDir
    Options --> Depth["depth: int"]
    Options --> Colors["colors: bool"]
    Options --> ShowHidden["showHidden: bool"]
```

**Console.dir Options Structure**

This enhancement allows developers to control the formatting of console output by passing configuration options such as depth, colors, and visibility of hidden properties.

Sources: [CHANGELOG.md:571]()

## DataView Module

The `DataView` module provides bindings to JavaScript's `DataView` object, which allows low-level access to binary data in `ArrayBuffer` instances.

### DataView Operations

```mermaid
graph LR
    subgraph "DataView Module"
        DVType["DataView.t<br/>abstract type"]
        Constructor["DataView constructor"]
        Getters["Getter methods<br/>(getInt8, getUint16, etc.)"]
        Setters["Setter methods<br/>(setInt8, setUint16, etc.)"]
    end
    
    subgraph "JavaScript API"
        JSDataView["DataView"]
        JSArrayBuffer["ArrayBuffer"]
        JSMethods["Native methods"]
    end
    
    Constructor --> JSDataView
    Getters --> JSMethods
    Setters --> JSMethods
    DVType --> JSDataView
    JSDataView --> JSArrayBuffer
```

**DataView Binding Structure**

### Endianness Support

The `DataView` module includes support for the `littleEndian` parameter, which controls byte order when reading or writing multi-byte values:

| Operation Type | littleEndian Parameter | Behavior |
|---------------|------------------------|----------|
| Read operations | `true` | Interpret bytes as little-endian |
| Read operations | `false` (default) | Interpret bytes as big-endian |
| Write operations | `true` | Store bytes in little-endian order |
| Write operations | `false` (default) | Store bytes in big-endian order |

The `littleEndian` feature enables platform-specific binary data handling, which is essential for working with binary protocols or file formats that specify byte order.

Sources: [CHANGELOG.md:216]()

## RegExp Module

The `RegExp` module provides comprehensive bindings to JavaScript's regular expression functionality, including pattern matching, searching, and manipulation.

### RegExp Type and Constructor

The module defines an abstract type `RegExp.t` that represents JavaScript's `RegExp` object. Regular expressions can be created through external constructors or by using ReScript's native regex literal syntax.

### RegExp Properties

```mermaid
graph TB
    RegExpT["RegExp.t"]
    
    RegExpT --> Source["source: string<br/>Pattern text"]
    RegExpT --> Flags["flags: string<br/>Flag combination"]
    RegExpT --> Global["global: bool<br/>'g' flag"]
    RegExpT --> IgnoreCase["ignoreCase: bool<br/>'i' flag"]
    RegExpT --> Multiline["multiline: bool<br/>'m' flag"]
    RegExpT --> Sticky["sticky: bool<br/>'y' flag"]
    RegExpT --> Unicode["unicode: bool<br/>'u' flag"]
    RegExpT --> LastIndex["lastIndex: int<br/>Search start position"]
```

**RegExp Object Properties**

### Core RegExp Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `RegExp.test` | `bool` | Tests if pattern matches string |
| `RegExp.exec` | `option<RegExp.Result.t>` | Executes search, returns match details |

### RegExp Flags Support

The `flags` property was added to provide access to all flags set on a regular expression as a single string:

```mermaid
graph LR
    FlagsProperty["RegExp.flags"]
    FlagString["string"]
    Composition["Concatenation of:<br/>g, i, m, s, u, y"]
    
    FlagsProperty --> FlagString
    FlagString --> Composition
    
    Example1["Example: 'gi'<br/>global + ignoreCase"]
    Example2["Example: 'mu'<br/>multiline + unicode"]
    
    Composition -.-> Example1
    Composition -.-> Example2
```

**RegExp Flags Property Structure**

Sources: [CHANGELOG.md:569]()

### RegExp.escape Function

The `RegExp.escape` binding provides access to the proposed JavaScript `RegExp.escape` static method, which escapes special characters in strings to be used as literal patterns in regular expressions:

```mermaid
graph LR
    UserString["User Input String<br/>(may contain regex metacharacters)"]
    EscapeFunc["RegExp.escape"]
    EscapedString["Escaped String<br/>(safe for regex pattern)"]
    RegExpConstructor["RegExp constructor"]
    SafeRegExp["RegExp instance<br/>(matches literal string)"]
    
    UserString --> EscapeFunc
    EscapeFunc --> EscapedString
    EscapedString --> RegExpConstructor
    RegExpConstructor --> SafeRegExp
```

**RegExp.escape Usage Flow**

This function is particularly useful when incorporating user input into regular expression patterns, as it ensures special characters like `*`, `+`, `?`, `[`, `]`, `(`, `)`, `{`, `}`, `^`, `$`, `|`, `\`, `.` are treated as literals rather than regex metacharacters.

Sources: [CHANGELOG.md:413]()

### Autocomplete Integration

The editor support provides autocomplete from the `RegExp` stdlib module when working with regex values:

```mermaid
graph TB
    RegexLiteral["Regex Literal<br/>%re('/pattern/')"]
    RegexValue["Value of type RegExp.t"]
    EditorAnalysis["rescript-editor-analysis"]
    Autocomplete["Autocomplete Suggestions"]
    
    RegexLiteral --> RegexValue
    RegexValue --> EditorAnalysis
    EditorAnalysis --> Autocomplete
    Autocomplete --> TestMethod["RegExp.test"]
    Autocomplete --> ExecMethod["RegExp.exec"]
    Autocomplete --> FlagsProperty["RegExp.flags"]
    Autocomplete --> SourceProperty["RegExp.source"]
```

**Editor Autocomplete for RegExp Methods**

Sources: [CHANGELOG.md:589]()

## Built-in 'in' Operator Support

ReScript provides support for JavaScript's `in` operator, which tests whether a property exists in an object. This is exposed through specific binding patterns in the standard library.

### Operator Binding Mechanism

```mermaid
graph LR
    subgraph "ReScript Syntax"
        InOperator["'in' operator usage"]
        PropertyCheck["Property existence check"]
    end
    
    subgraph "JavaScript Output"
        JSInOperator["'prop' in obj"]
        JSBoolean["boolean result"]
    end
    
    InOperator --> PropertyCheck
    PropertyCheck --> JSInOperator
    JSInOperator --> JSBoolean
```

**'in' Operator Translation**

The `in` operator is particularly useful when working with JavaScript objects where property existence needs to be tested before access, such as when interfacing with untyped JavaScript libraries or working with dynamic property access patterns.

Sources: Based on standard library architecture

## Additional JavaScript Bindings

Beyond the core bindings documented above, the standard library includes several other JavaScript API bindings:

### Intl Module

The `Intl` module provides bindings to JavaScript's internationalization API, including:

- `Intl.Collator` - Language-sensitive string comparison
- `Intl.DateTimeFormat` - Language-sensitive date/time formatting
- `Intl.ListFormat` - Language-sensitive list formatting
- `Intl.NumberFormat` - Language-sensitive number formatting
- `Intl.PluralRules` - Plural-sensitive formatting
- `Intl.RelativeTimeFormat` - Relative time formatting
- `Intl.Segmenter` - Locale-sensitive text segmentation

### Intl Binding Corrections

Several `Intl` bindings were corrected to return `array<string>` instead of their main type `t` for the `supportedLocalesOf` static methods across all Intl modules.

Sources: [CHANGELOG.md:110]()

### Iterator Module

The `Iterator` module provides bindings to JavaScript's `Iterator.prototype` methods:

```mermaid
graph TB
    IteratorModule["Iterator Module<br/>Stdlib_Iterator.res"]
    
    IteratorModule --> ForEach["Iterator.forEach"]
    IteratorModule --> Map["Iterator.map"]
    IteratorModule --> Filter["Iterator.filter"]
    IteratorModule --> Reduce["Iterator.reduce"]
    IteratorModule --> Find["Iterator.find"]
    IteratorModule --> Every["Iterator.every"]
    IteratorModule --> Some["Iterator.some"]
    
    ForEach --> JSProto["Iterator.prototype.forEach"]
    Map --> JSProto
    Filter --> JSProto
```

**Iterator Prototype Bindings**

The `Iterator.forEach` binding was updated to emit `Iterator.prototype.forEach` calls directly, aligning with the JavaScript specification.

Sources: [CHANGELOG.md:550](), [CHANGELOG.md:573]()

### TypedArray Support

The standard library includes support for `ArrayBuffer` and typed arrays with `@unboxed` attribute support:

| TypedArray Type | Element Type | Bytes per Element |
|-----------------|--------------|-------------------|
| `Int8Array` | 8-bit signed integer | 1 |
| `Uint8Array` | 8-bit unsigned integer | 1 |
| `Int16Array` | 16-bit signed integer | 2 |
| `Uint16Array` | 16-bit unsigned integer | 2 |
| `Int32Array` | 32-bit signed integer | 4 |
| `Uint32Array` | 32-bit unsigned integer | 4 |
| `Float32Array` | 32-bit floating point | 4 |
| `Float64Array` | 64-bit floating point | 8 |

These bindings enable efficient manipulation of binary data and interoperability with WebGL, Canvas, and other APIs that work with typed arrays.

Sources: [CHANGELOG.md:290]()

## Binding Implementation Patterns

### External Declaration Attributes

JavaScript bindings utilize several FFI attributes to map ReScript functions to JavaScript APIs:

```mermaid
graph TB
    Attributes["External Attributes"]
    
    Attributes --> Val["@val<br/>Global values/functions"]
    Attributes --> Send["@send<br/>Method calls"]
    Attributes --> New["@new<br/>Constructor calls"]
    Attributes --> Get["@get<br/>Property getters"]
    Attributes --> Set["@set<br/>Property setters"]
    Attributes --> Scope["@scope<br/>Namespace access"]
    
    Val --> Example1["@val external log: 'a => unit = 'console.log'"]
    Send --> Example2["@send external test: (RegExp.t, string) => bool"]
    New --> Example3["@new external make: string => RegExp.t = 'RegExp'"]
```

**External Attribute Usage in Bindings**

These attributes instruct the compiler on how to generate the corresponding JavaScript code. The binding modules are typically located in the runtime package and compiled alongside user code.

### Type Safety Guarantees

The bindings maintain type safety by:

1. **Abstract Types** - Using abstract types (e.g., `RegExp.t`, `DataView.t`) to prevent direct construction or manipulation
2. **Explicit External Declarations** - All JavaScript API access goes through explicitly typed external declarations
3. **Option Types** - Using `option<'a>` for operations that may fail or return null/undefined
4. **Phantom Types** - Leveraging phantom type parameters for additional compile-time constraints

Sources: Based on external declaration patterns from [CHANGELOG.md:60](), [CHANGELOG.md:61]()

## Usage Patterns

### Importing Bindings

JavaScript binding modules are part of the standard library and can be used directly without explicit imports:

```
// Console usage
Console.log("Hello, World!")
Console.error("An error occurred")

// RegExp usage
let pattern = %re("/\d+/g")
let result = RegExp.test(pattern, "test123")

// DataView usage
let buffer = ArrayBuffer.make(8)
let view = DataView.make(buffer)
```

### Shadowing Prevention

The compiler includes safeguards against shadowing global JavaScript values. When `@val` or `@scope` bindings shadow global identifiers, the compiler rewrites them using `globalThis` to ensure correct behavior.

Sources: [CHANGELOG.md:60](), [CHANGELOG.md:61]()

## Runtime Location

JavaScript bindings are implemented in ReScript source files located in the `@rescript/runtime` package. The runtime package is distributed separately from the main `rescript` package to optimize download sizes and enable sharing between projects.

```mermaid
graph TB
    MainPackage["rescript package"]
    RuntimePackage["@rescript/runtime package"]
    
    RuntimePackage --> CoreTypes["Core type definitions"]
    RuntimePackage --> JSBindings["JavaScript bindings<br/>(Console, RegExp, etc.)"]
    RuntimePackage --> Helpers["Runtime helper functions"]
    
    MainPackage --> Dependency["depends on"]
    Dependency --> RuntimePackage
    
    UserProject["User Project"]
    UserProject --> MainPackage
    UserProject --> RuntimePackage
```

**Runtime Package Structure**

The runtime package contains compiled JavaScript modules in both ES6 and CommonJS formats, located in `lib/es6/` and `lib/js/` directories respectively.

Sources: [package.json:81](), [CHANGELOG.md:285-286]()

---

