<!-- source: DeepWiki mcp.deepwiki.com · repo binref/refinery · page 2 Core Framework · fetched 2026-11-16 -->

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [refinery/lib/argformats.py](refinery/lib/argformats.py)
- [refinery/lib/frame.py](refinery/lib/frame.py)
- [refinery/lib/meta.py](refinery/lib/meta.py)
- [refinery/lib/tools.py](refinery/lib/tools.py)
- [refinery/units/__init__.py](refinery/units/__init__.py)
- [refinery/units/meta/cm.py](refinery/units/meta/cm.py)
- [refinery/units/meta/push.py](refinery/units/meta/push.py)
- [test/lib/test_argformats.py](test/lib/test_argformats.py)
- [test/lib/test_frame.py](test/lib/test_frame.py)
- [test/lib/test_meta.py](test/lib/test_meta.py)
- [test/units/meta/test_push.py](test/units/meta/test_push.py)
- [test/units/pattern/test_resub.py](test/units/pattern/test_resub.py)
- [test/units/test_misc.py](test/units/test_misc.py)

</details>



The Core Framework provides the foundational architecture that powers all of Binary Refinery's data processing capabilities. It encompasses the unit system for dynamic loading and command-line interface generation, the data model for handling binary chunks with metadata, the argument processing system with multibin syntax, pipeline orchestration, and pattern-based format detection.

For information about specific processing units that build on this framework, see [Processing Units](#3). For details about development workflow and testing, see [Development](#5).

## Unit System and Pipeline

The unit system forms the backbone of refinery's plugin architecture, providing dynamic discovery, loading, and command-line interface generation for all processing units.

### Unit Base Class and Registration

```mermaid
graph TB
    Unit["Unit (refinery.units.Unit)"] --> process["process(data)"]
    Unit --> reverse["reverse(data)"]
    Unit --> filter["filter(chunks)"]
    
    subgraph "Execution Flow"
        run["run()"] --> main["_main()"]
        main --> filter
        filter --> process
    end

    subgraph "Metadata & Arguments"
        Arg["Arg Annotation"] --> ArgParser["ArgumentParserWithKeywordHooks"]
        Unit --> args["self.args (Namespace)"]
    end
```

Units inherit from the `Unit` base class and implement the `process` method for data transformation [refinery/units/__init__.py:1-13](). The framework uses a metaclass `Executable` to handle automatic boilerplate for constructors and command-line integration [refinery/units/__init__.py:392-410]().

- **Reversibility**: Units can implement a `reverse` method to support bidirectional operations, triggered by the `-R` flag or unary negation in Python [refinery/units/__init__.py:4-15]().
- **Argument System**: Command-line parameters are defined using `Arg` annotations in the `__init__` method, which refinery automatically maps to an internal `args` namespace [refinery/units/__init__.py:19-44]().

For details, see [Unit System and Pipeline](#2.1).

Sources: [refinery/units/__init__.py:1-44](), [refinery/units/__init__.py:392-410](), [refinery/units/__init__.py:845-900]()

## Data Model and Metadata

The framework operates on `Chunk` objects that encapsulate binary data with associated metadata and scope information.

### Chunk and Metadata Architecture

```mermaid
graph TB
    Chunk["refinery.lib.frame.Chunk"] --> data["bytearray"]
    Chunk --> meta["refinery.lib.meta.LazyMetaOracle"]
    
    meta --> derivations["Intrinsic Derivations (size, md5, entropy)"]
    meta --> history["Variable History (refinery.lib.meta.metavars)"]
    
    subgraph "Framing"
        MAGIC["MAGIC (FEED1985...)"] --> FrameUnpacker["FrameUnpacker"]
        FrameUnpacker --> NestedChunks["Nested Frame Tree"]
    end
```

Binary data is wrapped in `Chunk` objects, which inherit from `bytearray` [refinery/lib/frame.py:178-182](). Each chunk carries a `meta` attribute powered by a `LazyMetaOracle`, allowing for "Magic Variables" like `size`, `entropy`, and `md5` to be computed only when accessed [refinery/lib/meta.py:68-89]().

- **Framing Protocol**: Refinery uses a specific binary framing protocol (prefixed by a `MAGIC` constant) to pass multiple data chunks between units in a single stream [refinery/lib/frame.py:154-175]().
- **Metadata Units**: Specialized units like `put`, `push`, `pop`, and `cm` (Common Meta) are used to manipulate these variables within a pipeline [refinery/lib/meta.py:8-24](), [refinery/units/meta/cm.py:10-31]().

For details, see [Data Model and Metadata](#2.2).

Sources: [refinery/lib/frame.py:154-182](), [refinery/lib/meta.py:1-111](), [refinery/units/meta/cm.py:10-31]()

## Binary Data Structures

Refinery includes a suite of low-level primitives for efficient binary manipulation, centered around stream-based reading and declarative structures.

- **MemoryFile**: A fast, file-like wrapper for bytes/bytearray objects [refinery/lib/meta.py:126]().
- **StructReader**: Provides a high-level interface for parsing complex binary formats, including bit-level granularity with `StructReaderBits`.
- **Declarative Structs**: The framework supports a `Struct` interface for defining binary layouts similar to C structs but with Pythonic flexibility.

For details, see [Binary Data Structures](#2.3).

Sources: [refinery/lib/meta.py:126](), [refinery/lib/tools.py:209-224]()

## Argument Processing and Multibin System

The **multibin** syntax is a core feature that allows arguments to be pre-processed using handlers before they reach the unit.

### Multibin Syntax and Delayed Evaluation

```mermaid
graph TB
    Input["'md5:password'"] --> DelayedArgument["DelayedBinaryArgument"]
    DelayedArgument --> Handler["md5 Handler"]
    Handler --> Result["5f4dcc3b..."]
    
    subgraph "Advanced Handlers"
        s["s: (UTF8)"]
        h["h: (Hex)"]
        unit["b64: (Unit)"]
        var["var: (Meta Variable)"]
    end
```

Arguments like `xor[var:key]:file:data.bin` are parsed into `DelayedArgument` objects [refinery/lib/argformats.py:79-85]().
- **Handlers**: Prefixes like `h:`, `s:`, `b64:`, or `hex:` transform the argument data [refinery/lib/argformats.py:4-18]().
- **Delayed Evaluation**: Handlers like `copy:` or `cut:` (shortcut `x:`) are evaluated only when the input data chunk is available, allowing arguments to reference offsets within the data being processed [refinery/lib/argformats.py:24-35]().
- **Meta Integration**: The `var:` and `eat:` handlers allow units to use metadata variables from the current chunk as operational arguments [refinery/lib/meta.py:28-35]().

For details, see [Pattern System](#2.4).

Sources: [refinery/lib/argformats.py:1-98](), [refinery/lib/meta.py:28-35]()

## Pattern System

The pattern library provides a centralized repository of regular expressions and signatures for identifying IOCs and file formats.

- **Indicators**: Pre-defined patterns for URLs, IPv4/6 addresses, email addresses, and more [refinery/lib/meta.py:74-77]().
- **Format Detection**: Heuristics for identifying compression, encryption, and specific file types (e.g., PE, ZIP) used by units like `carve` and `xtp`.
- **TLD Database**: Integration with Top-Level Domain lists to improve the accuracy of domain and URL extraction.

For details, see [Pattern System](#2.4).

Sources: [refinery/lib/meta.py:74-77](), [refinery/lib/argformats.py:127-128]()

---

