<!-- source: DeepWiki mcp.deepwiki.com · repo HaxeFoundation/haxe · page 7 Runtime Libraries · fetched 2026-11-17 -->

# Runtime Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/generators/genjs.ml](src/generators/genjs.ml)
- [std/List.hx](std/List.hx)
- [std/Reflect.hx](std/Reflect.hx)
- [std/StringTools.hx](std/StringTools.hx)
- [std/Type.hx](std/Type.hx)
- [std/cpp/EnumBase.hx](std/cpp/EnumBase.hx)
- [std/cpp/_std/Reflect.hx](std/cpp/_std/Reflect.hx)
- [std/cpp/_std/Type.hx](std/cpp/_std/Type.hx)
- [std/flash/Boot.hx](std/flash/Boot.hx)
- [std/flash/_std/Reflect.hx](std/flash/_std/Reflect.hx)
- [std/flash/_std/Type.hx](std/flash/_std/Type.hx)
- [std/haxe/io/Bytes.hx](std/haxe/io/Bytes.hx)
- [std/haxe/io/BytesBuffer.hx](std/haxe/io/BytesBuffer.hx)
- [std/haxe/io/BytesData.hx](std/haxe/io/BytesData.hx)
- [std/haxe/io/BytesInput.hx](std/haxe/io/BytesInput.hx)
- [std/haxe/io/BytesOutput.hx](std/haxe/io/BytesOutput.hx)
- [std/haxe/io/Input.hx](std/haxe/io/Input.hx)
- [std/haxe/io/Output.hx](std/haxe/io/Output.hx)
- [std/haxe/xml/Access.hx](std/haxe/xml/Access.hx)
- [std/haxe/xml/Fast.hx](std/haxe/xml/Fast.hx)
- [std/haxe/xml/Parser.hx](std/haxe/xml/Parser.hx)
- [std/haxe/xml/Printer.hx](std/haxe/xml/Printer.hx)
- [std/js/Boot.hx](std/js/Boot.hx)
- [std/js/_std/Reflect.hx](std/js/_std/Reflect.hx)
- [std/js/_std/Std.hx](std/js/_std/Std.hx)
- [std/js/_std/Type.hx](std/js/_std/Type.hx)
- [std/neko/Boot.hx](std/neko/Boot.hx)
- [std/neko/_std/Reflect.hx](std/neko/_std/Reflect.hx)
- [std/neko/_std/Type.hx](std/neko/_std/Type.hx)
- [std/php/Boot.hx](std/php/Boot.hx)
- [std/php/_std/Reflect.hx](std/php/_std/Reflect.hx)
- [std/php/_std/String.hx](std/php/_std/String.hx)
- [std/php/_std/StringTools.hx](std/php/_std/StringTools.hx)
- [std/php/_std/Type.hx](std/php/_std/Type.hx)
- [std/php/_std/haxe/xml/Parser.hx](std/php/_std/haxe/xml/Parser.hx)
- [std/python/Bytearray.hx](std/python/Bytearray.hx)
- [std/python/Bytes.hx](std/python/Bytes.hx)
- [tests/unit/src/unit/TestXML.hx](tests/unit/src/unit/TestXML.hx)
- [tests/unit/src/unit/issues/Issue11883.hx](tests/unit/src/unit/issues/Issue11883.hx)
- [tests/unit/src/unit/issues/Issue2633.hx](tests/unit/src/unit/issues/Issue2633.hx)

</details>



The Runtime Libraries in Haxe provide target-specific implementations of core language features and standard library functionality. They ensure that Haxe code works consistently across different target platforms by bridging the gap between Haxe's abstractions and each target platform's native capabilities. This page documents the architecture and implementation details of these runtime libraries.

For information about the macro system that runs at compile-time, see [Macro System](#5).

## Architecture Overview

Runtime libraries are organized by target platform, with each target having its own implementation of standard types and functions. The libraries consist of platform-specific implementations of basic types (like `String`, `Array`), reflection capabilities, and other core functionality.

The compiler uses a directory structure where `_std` directories contain target-specific overrides of the standard library. For example, the JavaScript implementation of `Type` is found in `std/js/_std/Type.hx`, while the generic interface is in `std/Type.hx`.

### Bridging Haxe to Target Runtimes

The following diagram illustrates how Haxe-specific runtime concepts (like `Boot` classes) map to target-specific implementations.

**Runtime Implementation Mapping**
```mermaid
graph TD
    subgraph "Haxe Core API"
        StdAPI["Std.hx"]
        TypeAPI["Type.hx"]
        ReflectAPI["Reflect.hx"]
        StringToolsAPI["StringTools.hx"]
    end
    
    subgraph "JavaScript Runtime (std/js/_std/)"
        JSBoot["js.Boot"]
        JSStd["Std.hx (JS)"]
        JSType["Type.hx (JS)"]
        JSReflect["Reflect.hx (JS)"]
        
        JSStd -- "calls" --> JSBoot
        JSType -- "calls" --> JSBoot
    end

    subgraph "PHP Runtime (std/php/)"
        PHPBoot["php.Boot"]
        PHPStd["Std.hx (PHP)"]
        PHPType["Type.hx (PHP)"]
        PHPReflect["Reflect.hx (PHP)"]
        
        PHPStd -- "uses" --> PHPBoot
        PHPType -- "uses" --> PHPBoot
    end

    StdAPI -.-> JSStd
    StdAPI -.-> PHPStd
    TypeAPI -.-> JSType
    TypeAPI -.-> PHPType
    StringToolsAPI -- "target-specific #if" --> JSStd
```
Sources: [std/js/_std/Std.hx:27-91](), [std/js/_std/Type.hx:35-230](), [std/php/Boot.hx:36-220](), [std/Type.hx:32-212](), [std/StringTools.hx:42-68]()

## Core Runtime Systems

### The Boot Process
Every Haxe target includes a "Boot" class (e.g., `js.Boot`, `php.Boot`, `flash.Boot`) responsible for initializing the runtime environment. This includes setting up error handlers, registering classes for reflection, and defining internal helper functions for type checking.

*   **PHP Boot**: Manages class `aliases`, `metadata` storage, and `getter`/`setter` registration for reflection [std/php/Boot.hx:36-54]().
*   **JS Boot**: Handles inheritance loops via `__interfLoop`, type checking via `__instanceof`, and string recursion for `Std.string` via `__string_rec` [std/js/Boot.hx:28-210]().
*   **Flash Boot**: Manages the stage initialization and trace output to the screen via `__trace` [std/flash/Boot.hx:47-169]().

### Reflection and Type Information
The reflection system provides runtime access to type information. While `Reflect` handles dynamic field access and method calls, `Type` manages class and enum relationships. Target-specific implementations often call into the `Boot` class, such as `js.Boot.__instanceof` [std/js/_std/Std.hx:34-34]().

For details, see [Type Reflection](#7.1).

### I/O and Networking
Haxe provides a cross-platform API for file system access and stream communication. The `haxe.io.Bytes` class is a fundamental building block for data manipulation, providing methods like `blit`, `sub`, and `compare` with per-target optimizations [std/haxe/io/Bytes.hx:83-215](). Cross-platform reading is handled by `haxe.io.Input` [std/haxe/io/Input.hx:34-55]().

For details, see [I/O and Networking](#7.3).

### Collections and Data Structures
Standard collections like `Array` and `Map` are optimized for each target. The runtime also provides advanced string manipulation via `StringTools`, which uses conditional compilation to invoke native platform functions like `encodeURIComponent` on JS or `java.net.URLEncoder` on Java [std/StringTools.hx:42-68]().

For details, see [Collections and Data Structures](#7.4).

## Target-Specific Implementations

### JavaScript Runtime
The JavaScript runtime leverages native JS features. For example, `Type.createEmptyInstance` uses `js.lib.Object.create` [std/js/_std/Type.hx:96-98](), and `Reflect.hasField` uses `hasOwnProperty` [std/js/_std/Reflect.hx:24-26](). The `genjs.ml` generator produces code that reserves keywords like `Infinity` or `console` to ensure clean output [src/generators/genjs.ml:87-96]().

### PHP Runtime
The PHP runtime utilizes native associative arrays (`NativeAssocArray`). The `php.Boot` class maintains a global list of registered Haxe classes in `aliases` to facilitate `Type.resolveClass` [std/php/Boot.hx:38-41](). It also provides a custom error handler that translates PHP warnings into Haxe exceptions [std/php/Boot.hx:63-75]().

### Flash/ActionScript Runtime
The Flash runtime provides integration with the AVM2. It includes specialized handling for enums via `enum_to_string` [std/flash/Boot.hx:85-98]() and manages high-level functionality like `fromCodePoint` for Unicode support [std/flash/Boot.hx:221-228]().

## Serialization System
Haxe includes a built-in serialization format that can preserve complex object graphs across different runtimes.

**Serialization and Data Flow**
```mermaid
graph LR
    subgraph "Data Structures"
        Bytes["haxe.io.Bytes"]
        Input["haxe.io.Input"]
    end

    subgraph "Serialization Logic"
        S["haxe.Serializer"]
        U["haxe.Unserializer"]
    end

    Bytes -- "read by" --> Input
    Input -- "provides data to" --> U
    S -- "outputs to" --> Bytes
```
Sources: [std/haxe/io/Bytes.hx:28-39](), [std/haxe/io/Input.hx:64-85](), [std/haxe/io/BytesInput.hx:1-20]()

The `Bytes` class provides the underlying buffer `b` (of type `BytesData`) used by I/O operations [std/haxe/io/Bytes.hx:31-31](). `Input` provides the high-level API to read various types like `readInt32` or `readFloat` from these buffers [std/haxe/io/Input.hx:199-212]().

---

## Child Pages
- [Type Reflection](#7.1) — Runtime type reflection, `Type` and `Reflect` APIs.
- [Platform-specific Libraries](#7.2) — Target overrides and `Boot` class details.
- [I/O and Networking](#7.3) — File system, Sockets, and `haxe.io` streams.
- [Collections and Data Structures](#7.4) — `Array`, `Map`, and `haxe.ds` implementations.

Sources:
- [std/php/Boot.hx:36-220]()
- [std/js/Boot.hx:28-210]()
- [std/js/_std/Type.hx:35-230]()
- [std/js/_std/Std.hx:27-91]()
- [std/flash/Boot.hx:47-260]()
- [std/Type.hx:32-212]()
- [std/Reflect.hx:29-201]()
- [std/StringTools.hx:38-232]()
- [std/haxe/io/Bytes.hx:28-215]()
- [std/haxe/io/Input.hx:34-263]()
- [src/generators/genjs.ml:27-112]()

---

