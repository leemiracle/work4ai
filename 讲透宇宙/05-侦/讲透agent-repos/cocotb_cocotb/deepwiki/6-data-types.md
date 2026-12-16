<!-- source: DeepWiki mcp.deepwiki.com · repo cocotb/cocotb · page 6 Data Types · fetched 2026-11-19 -->

# Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cocotb/queue.py](src/cocotb/queue.py)
- [src/cocotb/types/__init__.py](src/cocotb/types/__init__.py)
- [src/cocotb/types/_abstract_array.py](src/cocotb/types/_abstract_array.py)
- [src/cocotb/types/_array.py](src/cocotb/types/_array.py)
- [src/cocotb/types/_logic.py](src/cocotb/types/_logic.py)
- [src/cocotb/types/_logic_array.py](src/cocotb/types/_logic_array.py)
- [tests/pytest/test_array.py](tests/pytest/test_array.py)
- [tests/pytest/test_logic.py](tests/pytest/test_logic.py)
- [tests/pytest/test_logic_array.py](tests/pytest/test_logic_array.py)

</details>



This document describes cocotb's type system for representing hardware description language (HDL) signal values in Python. These types provide HDL-accurate representation of digital signal values with proper semantics for multi-state logic, arbitrary indexing schemes, and bit-vector operations.

For information about accessing HDL signals through handles, see [Handle System](#5). For information about triggers and simulation timing, see [Triggers](#4).

## Purpose and Scope

The cocotb type system bridges Python and HDL simulators by providing types that accurately represent hardware signal values while offering Pythonic APIs. This includes:

- Multi-state logic values (`Logic`, `Bit`) supporting HDL's 9-state and 2-state logic systems.
- Fixed-size bit vectors (`LogicArray`) with bitwise operations and numeric conversions.
- Generic arrays (`Array`) with HDL-style indexing via `Range` objects.
- Asynchronous queue types (`Queue`, `LifoQueue`, `PriorityQueue`) for coordinating producer-consumer patterns in testbenches.

These types are primarily used when reading from or writing to DUT signals via the handle system, and when manipulating signal values in testbench code.

## Type System Overview

```mermaid
graph TB
    subgraph "Core Logic Types"
        Logic["Logic<br/>(9-state single bit)"]
        Bit["Bit<br/>(2-state, subclass of Logic)"]
    end
    
    subgraph "Array Types"
        LogicArray["LogicArray<br/>(fixed-size Logic vector)"]
        Array["Array[T]<br/>(generic fixed-size array)"]
        AbstractArray["AbstractArray[T]<br/>(base class)"]
        AbstractMutableArray["AbstractMutableArray[T]<br/>(mutable base)"]
    end
    
    subgraph "Indexing"
        Range["Range<br/>(HDL-style indexing scheme)"]
    end
    
    subgraph "Async Coordination"
        AbstractQueue["AbstractQueue[T]<br/>(base queue)"]
        Queue["Queue[T]<br/>(FIFO)"]
        LifoQueue["LifoQueue[T]<br/>(LIFO)"]
        PriorityQueue["PriorityQueue[T]<br/>(priority-ordered)"]
    end
    
    Bit --> Logic
    LogicArray --> AbstractMutableArray
    Array --> AbstractMutableArray
    AbstractMutableArray --> AbstractArray
    
    LogicArray -.uses.-> Logic
    LogicArray -.uses.-> Range
    Array -.uses.-> Range
    
    Queue --> AbstractQueue
    LifoQueue --> AbstractQueue
    PriorityQueue --> AbstractQueue
```

**Type Hierarchy Overview**

Sources: [src/cocotb/types/__init__.py:1-22](), [src/cocotb/types/_logic.py:62-110](), [src/cocotb/types/_logic_array.py:35-48](), [src/cocotb/types/_array.py:18-138](), [src/cocotb/queue.py:43-236]()

## Logic and LogicArray

For details, see [Logic and LogicArray](#6.1).

### Logic - 9-State Digital Signal Values

The `Logic` type represents single-bit HDL signal values using VHDL's 9-state `std_ulogic` model [src/cocotb/types/_logic.py:63-68](). It supports the values `U`, `X`, `0`, `1`, `Z`, `W`, `L`, `H`, and `-` [src/cocotb/types/_logic.py:66-66]().

- **Construction**: `Logic` objects are constructed from strings, integers, booleans, or other `Logic` instances [src/cocotb/types/_logic.py:126-147]().
- **Bitwise Operations**: Supports `&`, `|`, `^`, and `~` with HDL semantics [src/cocotb/types/_logic.py:149-214]().
- **Bit**: A subclass of `Logic` that only accepts `0` and `1` values, modeling 2-state logic [src/cocotb/types/_logic.py:307-310]().

### LogicArray - Fixed-Size Logic Vectors

`LogicArray` represents fixed-size bit vectors where each element is a `Logic` value [src/cocotb/types/_logic_array.py:36-38](). It provides HDL-accurate representation with bitwise operations and numeric conversions.

- **Internal Representation**: Uses a "triple representation" (string, integer, and array of `Logic`) for performance optimization [src/cocotb/types/_logic_array.py:194-204]().
- **Numeric Conversions**: Supports `to_unsigned()`, `to_signed()`, and `to_bytes()` [src/cocotb/types/_logic_array.py:444-486]().
- **Indexing**: Uses inclusive right bounds, common in HDLs [src/cocotb/types/_logic_array.py:684-722]().

Sources: [src/cocotb/types/_logic.py:62-334](), [src/cocotb/types/_logic_array.py:35-869](), [tests/pytest/test_logic.py:13-51](), [tests/pytest/test_logic_array.py:13-30]()

## Array and Range

For details, see [Array and Range](#6.2).

### Array - Generic Fixed-Size Arrays

`Array[T]` is a generic fixed-size, arbitrarily-indexed container [src/cocotb/types/_array.py:19-21](). Unlike Python lists, its size cannot change, and it supports non-zero-based indexing via `Range` [src/cocotb/types/_array.py:33-40]().

### Range - HDL-Style Indexing Schemes

`Range` defines the indexing scheme (left bound, direction, right bound) for `Array` and `LogicArray` [src/cocotb/types/_range.py:11-15]().

```mermaid
graph LR
    subgraph "HDL Range"
        HDLLeft["left"]
        HDLRight["right (inclusive)"]
        HDLDir["direction: 'to' or 'downto'"]
    end
    
    subgraph "Construction Forms"
        TwoArg["Range(left, right)<br/>direction inferred"]
        ThreeArg["Range(left, 'to'/'downto', right)<br/>explicit direction"]
    end
    
    TwoArg --> HDLLeft
    TwoArg --> HDLRight
    ThreeArg --> HDLDir
```

**Range Construction Mapping**

Sources: [src/cocotb/types/_array.py:18-138](), [src/cocotb/types/_range.py:11-198](), [src/cocotb/types/_abstract_array.py:16-132]()

## Queue Types

For details, see [Queue Types](#6.3).

cocotb provides async-aware queue types for coordinating producer and consumer coroutines in testbenches [src/cocotb/queue.py:44-49]().

- **Types**: Includes `Queue` (FIFO), `LifoQueue` (Stack), and `PriorityQueue` [src/cocotb/queue.py:172-236]().
- **Blocking**: `await put()` blocks if the queue is full, and `await get()` blocks if the queue is empty [src/cocotb/queue.py:126-157]().
- **Implementation**: Uses `cocotb.triggers.Event` and `cocotb.task.Task` to manage waiting coroutines [src/cocotb/queue.py:51-58]().

```mermaid
graph TB
    subgraph "Async Coordination"
        AwaitPut["await queue.put(item)<br/>blocks if full"]
        AwaitGet["await queue.get()<br/>blocks if empty"]
    end
    
    subgraph "Internal State"
        Getters["_getters: deque[tuple[Event, Task]]"]
        Putters["_putters: deque[tuple[Event, Task]]"]
    end
    
    AwaitPut --> Putters
    AwaitGet --> Getters
```

**Queue Async Coordination**

Sources: [src/cocotb/queue.py:1-236](), [src/cocotb/task.py:1-16]()

---

