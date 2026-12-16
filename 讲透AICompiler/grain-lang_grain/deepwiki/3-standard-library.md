<!-- source: DeepWiki mcp.deepwiki.com · repo grain-lang/grain · page 3 Standard Library · fetched 2026-11-17 -->

# Standard Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [cli/CHANGELOG.md](cli/CHANGELOG.md)
- [cli/package.json](cli/package.json)
- [compiler/CHANGELOG.md](compiler/CHANGELOG.md)
- [compiler/dune-project](compiler/dune-project)
- [compiler/esy.json](compiler/esy.json)
- [compiler/package.json](compiler/package.json)
- [package.json](package.json)
- [stdlib/CHANGELOG.md](stdlib/CHANGELOG.md)
- [stdlib/package.json](stdlib/package.json)
- [stdlib/pervasives.gr](stdlib/pervasives.gr)

</details>



The Grain Standard Library provides the core modules, types, and functions that form the foundation of Grain programming. It includes everything from basic data types and operations to advanced data structures and system interfaces. This document provides an overview of the standard library's organization and components.

For details on compiler architecture and how the standard library fits into the compilation process, see [Architecture](#2).

## Overview

The standard library is automatically included with every Grain installation. It consists of numerous modules organized by functionality, from primitive operations to comprehensive utilities for working with collections, files, and other resources.

```mermaid
flowchart TD
    subgraph "Standard Library Organization"
        Core["Core (Pervasives)"]
        BaseTypes["Base Types"]
        DataStructures["Data Structures"]
        SystemInterfaces["System Interfaces"]
        Utilities["Utilities"]
    end

    Core --> BaseTypes
    Core --> DataStructures
    DataStructures --> SystemInterfaces
    BaseTypes --> Utilities
    BaseTypes --> SystemInterfaces
```

Sources: [stdlib/package.json:1-50](), [package.json:1-22]()

## Pervasives Module

The Pervasives module serves as the global environment for Grain programs and is automatically imported into every file. It provides fundamental operators, equality functions, conversion utilities, and basic error handling.

```mermaid
flowchart TD
    subgraph "Pervasives Components"
        Logic["Logical Operators
        (!, &&, ||)"]
        Comparison["Comparison Operators
        (==, !=, is, isnt, <, >, <=, >=)"]
        Arithmetic["Arithmetic Operators
        (+, -, *, /, %, **)"]
        Bitwise["Bitwise Operators
        (lnot, &, |, ^, <<, >>>, >>)"]
        Conversion["Conversion Functions
        (toString, print)"]
        Control["Control Constructs
        (assert, throw, fail)"]
        Utility["Utility Functions
        (ignore, identity, box, unbox)"]
    end

    Pervasives --> Logic
    Pervasives --> Comparison
    Pervasives --> Arithmetic
    Pervasives --> Bitwise
    Pervasives --> Conversion
    Pervasives --> Control
    Pervasives --> Utility
```

Sources: [stdlib/pervasives.gr:1-254]()

Pervasives imports several runtime modules and exposes their functionality with convenient operator syntax:

```
from "runtime/equal" include Equal
use Equal.{ equal as (==) }
from "runtime/compare" include Compare
use Compare.{ compare }
```

Key functionality provided by Pervasives includes:

| Category | Examples |
|----------|----------|
| Logical Operators | `!`, `&&`, `\|\|` |
| Equality | `==`, `!=`, `is`, `isnt` |
| Comparison | `<`, `>`, `<=`, `>=` |
| Arithmetic | `+`, `-`, `*`, `/`, `%`, `**` |
| Bitwise Operations | `lnot`, `&`, `\|`, `^`, `<<`, `>>>`, `>>` |
| String Operations | `++` (concatenation) |
| Conversion | `toString`, `print` |
| Control | `assert`, `throw`, `fail`, `ignore`, `identity` |
| State | `box`, `unbox` |

Sources: [stdlib/pervasives.gr:11-211]()

## Base Types

The standard library provides comprehensive support for working with fundamental data types through specialized modules:

### Number Types

Grain supports multiple numeric types with dedicated modules:

```mermaid
flowchart LR
    subgraph "Number Types"
        Number["Number
        (General numeric operations)"]
        Int32["Int32
        (32-bit integers)"]
        Int64["Int64
        (64-bit integers)"]
        Float32["Float32
        (32-bit floating point)"]
        Float64["Float64
        (64-bit floating point)"]
        Uint32["Uint32
        (Unsigned 32-bit integers)"]
        Uint64["Uint64
        (Unsigned 64-bit integers)"]
        Rational["Rational
        (Rational numbers)"]
        BigInt["BigInt
        (Arbitrary precision integers)"]
    end

    Number --- Int32
    Number --- Int64
    Number --- Float32
    Number --- Float64
    Number --- Uint32
    Number --- Uint64
    Number --- Rational
    Number --- BigInt
```

Sources: [CHANGELOG.md:30-270](), [stdlib/CHANGELOG.md:130-208]()

### String & Character Handling

String and Char modules provide functions for working with text:

| Module | Key Functionality |
|--------|-------------------|
| String | Creation, manipulation, searching, comparison |
| Char | Character operations, code point handling, comparisons |
| Regex | Pattern matching, searching, replacing |

The String module includes functions for common operations like `length`, `slice`, `indexOf`, `concat`, `replace`, and conversion functions.

Sources: [stdlib/CHANGELOG.md:170-205]()

## Data Structures

Grain's standard library provides a rich set of data structures for various use cases:

```mermaid
flowchart TD
    subgraph "Data Structures"
        direction TB
        Collections["Collections"]
        MutableStructures["Mutable Structures"]
        ImmutableStructures["Immutable Structures"]
        BinaryData["Binary Data"]
    end

    Collections --> List["List"]
    Collections --> Array["Array"]
    Collections --> Map["Map"]
    Collections --> Set["Set"]

    MutableStructures --> Queue["Queue"]
    MutableStructures --> Stack["Stack"]
    MutableStructures --> PriorityQueue["PriorityQueue"]
    
    ImmutableStructures --> ImmutableQueue["ImmutableQueue"]
    ImmutableStructures --> ImmutableStack["ImmutableStack"]
    ImmutableStructures --> ImmutableMap["ImmutableMap"]
    ImmutableStructures --> ImmutableSet["ImmutableSet"]
    ImmutableStructures --> ImmutableArray["ImmutableArray"]
    ImmutableStructures --> ImmutablePriorityQueue["ImmutablePriorityQueue"]
    
    BinaryData --> Buffer["Buffer"]
    BinaryData --> Bytes["Bytes"]
```

Sources: [stdlib/CHANGELOG.md:92-124](), [stdlib/CHANGELOG.md:286-368]()

Recent updates to the standard library have organized data structures into mutable and immutable variants, providing similar APIs but with different behaviors regarding modification:

| Category | Modules | Description |
|----------|---------|-------------|
| Basic Collections | List, Array | Core sequential data structures |
| Mutable Collections | Queue, Stack, Map, Set, PriorityQueue | Can be modified in place |
| Immutable Collections | ImmutableQueue, ImmutableStack, ImmutableMap, ImmutableSet, ImmutableArray, ImmutablePriorityQueue | Create new instances on modification |
| Binary Data | Buffer, Bytes | For working with binary data |

Most collection modules provide standard operations like:
- Creation (empty, make, fromArray, etc.)
- Addition (add, push, insert)
- Removal (remove, pop, delete)
- Access (get, includes, contains)
- Iteration (forEach, map, reduce)
- Conversion (toArray, toList)

Sources: [stdlib/CHANGELOG.md:170-208]()

## System Interfaces

The standard library provides modules for interacting with the operating system and external environment:

```mermaid
flowchart TD
    subgraph "System Interfaces"
        File["File
        (File system operations)"]
        Path["Path
        (Path manipulation)"]
        Process["Process
        (Process information)"]
        Random["Random
        (Random number generation)"]
        Marshal["Marshal
        (Data serialization)"]
        Uri["Uri
        (URI parsing and manipulation)"]
        Json["Json
        (JSON parsing and generation)"]
    end

    File --> Path
    File --> Bytes
    Process --> File
    Marshal --> Json
```

Sources: [stdlib/CHANGELOG.md:130-200](), [stdlib/CHANGELOG.md:300-380]()

Key system modules include:

| Module | Description |
|--------|-------------|
| File | File I/O operations, directory management |
| Path | Cross-platform path manipulation |
| Process | Working with the current process and environment |
| Random | Pseudo-random number generation |
| Marshal | Data serialization and deserialization |
| Uri | URI parsing and manipulation utilities |
| Json | JSON data format support |

These modules have been reorganized in recent versions, with system modules moving from the `sys` namespace to `wasi` to better reflect their implementation using WebAssembly System Interface (WASI).

Sources: [stdlib/CHANGELOG.md:196]()

## Using the Standard Library

### Importing Modules

To use a module from the standard library, you need to import it. Grain provides a few ways to import modules:

```
// Import the entire module
import Array from "array"

// Import specific functions
from "array" include Array
use Array.{ length, map }

// Import and alias functions
from "list" include List
use List.{ map as listMap }
```

### Module Inclusion

The Pervasives module is automatically imported into every Grain program, so its functions and operators are available without explicit imports.

```
// These are available without imports
let sum = 1 + 2
let message = "Hello" ++ " World"
print(message)
```

Sources: [stdlib/pervasives.gr:1-10]()

## Recent Enhancements

The standard library continues to evolve with each release, adding new functionality and improving performance. Recent notable additions include:

1. Enhanced numeric operations with dedicated modules for different number types
2. Improved handling of strings and characters with additional utility functions
3. New data structures like ImmutableMap, ImmutableSet, PriorityQueue
4. Better system interfaces with Path and Uri modules
5. Performance optimizations for core data structures

The organization of the standard library has also been improved by:
- Separating mutable and immutable data structures
- Moving system interfaces to the WASI namespace
- Using operator syntax for common operations
- Adding default arguments to simplify function calls

Sources: [stdlib/CHANGELOG.md:52-200]()

## Version Compatibility

The standard library maintains a versioning scheme aligned with the Grain language itself. The current version of the standard library is 0.6.6 as indicated in the package information.

Significant breaking changes may occur between minor versions during the pre-1.0 development phase. Refer to the changelog for details when upgrading.

Sources: [stdlib/package.json:3](), [.release-please-manifest.json:1]()

---

