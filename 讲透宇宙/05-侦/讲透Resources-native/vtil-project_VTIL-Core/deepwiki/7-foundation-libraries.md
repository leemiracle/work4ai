<!-- source: DeepWiki mcp.deepwiki.com · repo vtil-project/VTIL-Core · page 7 Foundation Libraries · fetched 2026-11-16 -->

# Foundation Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-Common/io/fileio.hpp](VTIL-Common/io/fileio.hpp)
- [VTIL-Common/io/formatting.hpp](VTIL-Common/io/formatting.hpp)
- [VTIL-Common/math/bitwise.hpp](VTIL-Common/math/bitwise.hpp)
- [VTIL-Common/math/operable.hpp](VTIL-Common/math/operable.hpp)
- [VTIL-Common/math/operators.hpp](VTIL-Common/math/operators.hpp)
- [VTIL-Common/util/copy_on_write.hpp](VTIL-Common/util/copy_on_write.hpp)
- [VTIL-Common/util/detached_queue.hpp](VTIL-Common/util/detached_queue.hpp)
- [VTIL-Common/util/object_pool.hpp](VTIL-Common/util/object_pool.hpp)
- [VTIL-Common/util/type_helpers.hpp](VTIL-Common/util/type_helpers.hpp)

</details>



The Foundation Libraries provide the core utilities, mathematical operations, memory management primitives, and I/O facilities that underpin all components of VTIL-Core. These libraries form the base layer upon which the architecture, symbolic execution, and compiler systems are built.

This document covers the essential utility classes, mathematical operators, memory management systems, and I/O helpers. For information about the core VTIL intermediate representation structures, see [Core Architecture](#3). For details about symbolic math in the context of expressions and simplification, see [Symbolic Execution System](#4) and [Expression Simplification](#5).

## Foundation Libraries Overview

The foundation libraries are organized into several key areas that provide comprehensive support for VTIL-Core's operations:

```mermaid
graph TB
    subgraph "Foundation Libraries (VTIL-Common)"
        subgraph "Math & Bitwise"
            BITWISE["bit_vector<br/>• Bit manipulation<br/>• Unknown bit tracking<br/>• Partial evaluation"]
            OPERATORS["operator_id & operators<br/>• Mathematical operations<br/>• Evaluation system<br/>• Operation descriptors"]
            OPERABLE["operable<br/>• Operator overloading<br/>• Expression building<br/>• Type-safe math"]
        end
        
        subgraph "Memory Management"
            COW["shared_reference<br/>• Copy-on-write semantics<br/>• Reference counting<br/>• Temporary objects"]
            POOL["object_pool<br/>• Fast allocation<br/>• Thread-safe buckets<br/>• Local buffering"]
            QUEUE["detached_queue<br/>• Lock-free operations<br/>• In-place linking<br/>• Atomic variants"]
        end
        
        subgraph "I/O & Formatting"
            FORMAT["formatting<br/>• String conversion<br/>• Type name resolution<br/>• Debug output"]
            FILEIO["fileio<br/>• Binary I/O<br/>• Text operations<br/>• Path handling"]
        end
        
        subgraph "Utility Classes"
            HELPERS["type_helpers<br/>• Type traits<br/>• Concepts<br/>• Template utilities"]
            OTHERS["Additional Utilities<br/>• Time handling<br/>• Intrinsics<br/>• Cross-platform support"]
        end
    end
    
    subgraph "VTIL Core Systems"
        ARCH["VTIL-Architecture"]
        SYMEX["VTIL-SymEx"]
        COMPILER["VTIL-Compiler"]
    end
    
    BITWISE --> ARCH
    OPERATORS --> SYMEX
    OPERABLE --> SYMEX
    COW --> ARCH
    POOL --> ARCH
    FORMAT --> ARCH
    HELPERS --> ARCH
    
    BITWISE --> SYMEX
    COW --> SYMEX
    POOL --> SYMEX
    
    BITWISE --> COMPILER
    OPERATORS --> COMPILER
    COW --> COMPILER
```

**Sources:** [VTIL-Common/math/bitwise.hpp](), [VTIL-Common/math/operators.hpp](), [VTIL-Common/math/operable.hpp](), [VTIL-Common/util/copy_on_write.hpp](), [VTIL-Common/util/object_pool.hpp](), [VTIL-Common/io/formatting.hpp](), [VTIL-Common/util/type_helpers.hpp]()

## Math and Bitwise Operations

The mathematical foundation of VTIL-Core centers around three key components that enable precise bit-level operations and symbolic mathematics.

### Bit Vector System

The `bit_vector` class provides the core data structure for representing values with partial knowledge, supporting both known and unknown bits:

```mermaid
graph LR
    subgraph "bit_vector Components"
        BV["bit_vector"]
        KNOWN["known_bits<br/>uint64_t"]
        UNKNOWN["unknown_bits<br/>uint64_t"] 
        SIZE["bit_count<br/>bitcnt_t"]
    end
    
    subgraph "Operations"
        CONSTRUCT["Constructors<br/>• Known values<br/>• Partial knowledge<br/>• All unknown"]
        METHODS["Methods<br/>• at(n) → bit_state<br/>• resize(size, signed)<br/>• get<T>() → optional<T>"]
        STATES["bit_state enum<br/>• zero = -1<br/>• unknown = 0<br/>• one = +1"]
    end
    
    BV --> KNOWN
    BV --> UNKNOWN  
    BV --> SIZE
    BV --> CONSTRUCT
    BV --> METHODS
    METHODS --> STATES
```

Key features include:
- **Partial Knowledge Tracking**: Unknown bits are tracked separately from known bits
- **Type-Safe Access**: `get<T>()` returns `std::optional<T>` for safe value extraction
- **Bit-Level Operations**: Direct access to individual bits via `at(n)` and `operator[]`
- **Flexible Construction**: Support for fully known, partially known, and completely unknown values

**Sources:** [VTIL-Common/math/bitwise.hpp:413-529]()

### Mathematical Operators

The operator system provides a comprehensive enumeration and evaluation framework for mathematical operations:

| Category | Operators | Description |
|----------|-----------|-------------|
| **Bitwise** | `bitwise_and`, `bitwise_or`, `bitwise_xor`, `bitwise_not` | Basic bit manipulation |
| **Shifts** | `shift_left`, `shift_right`, `rotate_left`, `rotate_right` | Bit shifting operations |
| **Arithmetic** | `add`, `subtract`, `multiply`, `divide`, `remainder` | Signed arithmetic |
| **Unsigned** | `umultiply`, `udivide`, `uremainder`, `umultiply_high` | Unsigned variants |
| **Comparison** | `greater`, `less`, `equal`, `ugreater`, `uless` | Signed/unsigned comparison |
| **Special** | `popcnt`, `bitscan_fwd`, `bit_test`, `mask` | Specialized operations |

Each operator is described by an `operator_desc` structure containing metadata about complexity, commutativity, and operand requirements.

**Sources:** [VTIL-Common/math/operators.hpp:39-116](), [VTIL-Common/math/operators.hpp:176-227]()

### Operable System

The `operable` template provides operator overloading for mathematical expression building:

```mermaid
graph TD
    subgraph "Operable Framework"
        BASE["operable<base_type>"]
        VALUE["value: bit_vector"]
        CONCEPTS["Concepts<br/>• CustomOperable<br/>• Operable<br/>• is_xoperable()"]
    end
    
    subgraph "Operator Overloads"
        BINARY["Binary Operators<br/>• operator+, operator-<br/>• operator*, operator/<br/>• operator&, operator|"]
        UNARY["Unary Operators<br/>• operator~<br/>• operator-<br/>• __popcnt, __bsf"]
        SPECIAL["Special Functions<br/>• mulhi, umulhi<br/>• __cast, __ucast<br/>• __max, __min"]
    end
    
    subgraph "Type System"
        TRAITS["Type Resolution<br/>• strip_operable_t<br/>• xop_result<br/>• operator_hint_sign"]
        BUILDER["Expression Builder<br/>• make_operable<R><br/>• Lazy evaluation<br/>• Cross-type operations"]
    end
    
    BASE --> VALUE
    BASE --> BINARY
    BASE --> UNARY
    BASE --> SPECIAL
    CONCEPTS --> TRAITS
    TRAITS --> BUILDER
```

The operable system enables natural mathematical syntax while maintaining type safety and supporting both integral types and custom mathematical objects.

**Sources:** [VTIL-Common/math/operable.hpp:54-90](), [VTIL-Common/math/operable.hpp:191-258]()

## Memory Management

VTIL-Core employs sophisticated memory management to optimize performance while maintaining safety, particularly for tree-like data structures and frequent allocations.

### Copy-on-Write References

The `shared_reference<T>` system provides efficient sharing with copy-on-write semantics:

```mermaid
graph LR
    subgraph "shared_reference Structure"
        SR["shared_reference<T>"]
        PTR["pointer: 63-bit"]
        TEMP["temporary: 1-bit"]
        ENTRY["object_entry<br/>• T object<br/>• atomic<long> refcount"]
    end
    
    subgraph "Operations"
        COPY["Copy Semantics<br/>• Reference increment<br/>• Temporary handling<br/>• Shared ownership"]
        OWN["Ownership<br/>• own() → T*<br/>• Copy-on-write<br/>• Unique access"]
        TEMP_OPS["Temporary References<br/>• make_local_reference<br/>• Stack-based objects<br/>• Zero-cost sharing"]
    end
    
    SR --> PTR
    SR --> TEMP
    PTR --> ENTRY
    SR --> COPY
    SR --> OWN
    SR --> TEMP_OPS
```

Key features:
- **Reference Counting**: Atomic reference counting for thread safety
- **Temporary Objects**: Special handling for stack-based temporary references
- **Lazy Copying**: Copy-on-write semantics minimize unnecessary allocations
- **Type Safety**: Const-correctness and automatic lifetime management

**Sources:** [VTIL-Common/util/copy_on_write.hpp:89-332]()

### Object Pooling

The `object_pool<T>` provides fast, thread-safe allocation for frequently created objects:

```mermaid
graph TB
    subgraph "Object Pool Architecture"
        POOL["object_pool<T>"]
        BUCKETS["Bucket System<br/>• Thread-local buckets<br/>• Load balancing<br/>• Contention reduction"]
        LOCAL["Local Proxy<br/>• Buffer management<br/>• Batch operations<br/>• Automatic flushing"]
    end
    
    subgraph "Pool Management"
        INSTANCE["pool_instance<br/>• object_entry arrays<br/>• Size tracking<br/>• Growth strategy"]
        GROWTH["Growth Policy<br/>• Initial: 8MB<br/>• Factor: 2x<br/>• Cap: 64MB"]
        QUEUE["Free Queue<br/>• detached_queue<br/>• Lock-free operations<br/>• LIFO ordering"]
    end
    
    subgraph "Thread Safety"
        ATOMIC["Atomic Operations<br/>• Reference counting<br/>• Queue management<br/>• Memory ordering"]
        TLS["Thread-Local Storage<br/>• task_local proxy<br/>• Automatic cleanup<br/>• Balanced distribution"]
    end
    
    POOL --> BUCKETS
    POOL --> LOCAL
    BUCKETS --> INSTANCE
    INSTANCE --> GROWTH
    INSTANCE --> QUEUE
    LOCAL --> ATOMIC
    LOCAL --> TLS
```

The pool system optimizes for:
- **High Throughput**: Minimal lock contention through bucketing
- **Memory Efficiency**: Automatic growth with configurable limits  
- **Thread Safety**: Lock-free operations where possible
- **Automatic Management**: RAII cleanup and deferred destruction

**Sources:** [VTIL-Common/util/object_pool.hpp:64-357]()

### Detached Queues

The `detached_queue<T>` provides lock-free linked list operations using in-place keys:

```mermaid
graph LR
    subgraph "Detached Queue Components"
        DQ["detached_queue<T>"]
        KEY["detached_queue_key<T><br/>• prev pointer<br/>• next pointer<br/>• get(member_ref)"]
        ATOMIC["atomic_detached_queue<T><br/>• Spinlock protection<br/>• Memory ordering<br/>• Thread safety"]
    end
    
    subgraph "Operations"
        INSERT["Insertion<br/>• emplace_front<br/>• emplace_back<br/>• Bulk operations"]
        REMOVE["Removal<br/>• pop_front<br/>• pop_back<br/>• erase(key)"]
        ACCESS["Access<br/>• front/back<br/>• size/empty<br/>• No allocation"]
    end
    
    DQ --> KEY
    DQ --> ATOMIC
    KEY --> INSERT
    KEY --> REMOVE
    KEY --> ACCESS
```

Detached queues enable zero-allocation container operations by embedding queue metadata directly in the contained objects.

**Sources:** [VTIL-Common/util/detached_queue.hpp:54-238]()

## I/O and Formatting

### String Formatting System

The formatting system provides comprehensive string conversion capabilities for debugging and output:

| Feature | Implementation | Purpose |
|---------|----------------|---------|
| **Type Names** | `static_type_name<T>()`, `dynamic_type_name()` | RTTI-based type identification |
| **Custom Conversion** | `CustomStringConvertible` concept | User-defined `to_string()` methods |
| **Automatic Conversion** | `as_string()` function | Handles containers, tuples, optionals |
| **Format Strings** | `format::str()` function | Printf-style formatting with safety |

The system automatically handles complex types including containers, tuples, and optional values:

```cpp
// Automatic container formatting
std::vector<int> vec = {1, 2, 3};
auto str = format::as_string(vec); // Results in "{1, 2, 3}"

// Tuple formatting  
auto tuple = std::make_tuple(42, "hello", true);
auto str2 = format::as_string(tuple); // Results in "{42, hello, true}"
```

**Sources:** [VTIL-Common/io/formatting.hpp:149-393]()

### File I/O Utilities

The `file` namespace provides simple interfaces for common file operations:

```mermaid
graph LR
    subgraph "File I/O Operations"
        BINARY["Binary I/O<br/>• read_raw<T><br/>• write_raw<br/>• Trivial types only"]
        TEXT["Text I/O<br/>• read_lines<br/>• read_string<br/>• write_lines"]
        SAFETY["Safety Features<br/>• Exception handling<br/>• Size validation<br/>• Type constraints"]
    end
    
    subgraph "Supported Types"
        CONTAINERS["Containers<br/>• std::vector<br/>• Iterable types<br/>• Linear containers"]
        STRINGS["String Types<br/>• std::string<br/>• std::wstring<br/>• Basic templates"]
        PATHS["Path Handling<br/>• std::filesystem::path<br/>• Cross-platform<br/>• Unicode support"]
    end
    
    BINARY --> CONTAINERS
    TEXT --> STRINGS
    SAFETY --> PATHS
```

**Sources:** [VTIL-Common/io/fileio.hpp:38-162]()

## Utility Classes

### Type Helper System

The type helper system provides extensive compile-time type manipulation and concepts:

```mermaid
graph TB
    subgraph "Core Type Utilities"
        CONCEPTS["Concepts<br/>• Integral, Trivial<br/>• Iterable, String<br/>• Atomic, Duration"]
        TRAITS["Type Traits<br/>• is_specialization_v<br/>• is_linear_iterable_v<br/>• Const manipulation"]
        HELPERS["Helper Functions<br/>• make_const/mutable<br/>• carry_const<br/>• ptr_at, ref_at"]
    end
    
    subgraph "Advanced Features"
        SERIES["Series Generation<br/>• make_expanded_series<br/>• make_visitor_series<br/>• Compile-time loops"]
        BITCAST["Bit Casting<br/>• bit_cast<T><br/>• as_bytes<br/>• Trivial types"]
        STATIC["Static Construction<br/>• make_static<T><br/>• make_default<T><br/>• static_default"]
    end
    
    CONCEPTS --> TRAITS
    TRAITS --> HELPERS
    HELPERS --> SERIES
    SERIES --> BITCAST
    BITCAST --> STATIC
```

Key utilities include:
- **Concept Definitions**: Modern C++20 concepts for type constraints
- **Const Manipulation**: Safe const-casting with documentation requirements
- **Template Metaprogramming**: Compile-time series generation and type manipulation
- **Memory Operations**: Safe bit-casting and byte-level access

**Sources:** [VTIL-Common/util/type_helpers.hpp:42-403]()

### Additional Utilities

The foundation libraries include several other utility systems:

| Component | File | Purpose |
|-----------|------|---------|
| **Intrinsics** | `util/intrinsics.hpp` | Platform-specific optimizations |
| **Time Handling** | `util/time.hpp` | Duration formatting and manipulation |
| **Assertions** | `io/asserts.hpp` | Debug assertions and error handling |
| **Logging** | `io/logger.hpp` | Structured logging with formatting |
| **Relaxed Atomics** | `util/relaxed_atomics.hpp` | Memory-ordering helpers |

These components provide cross-platform compatibility, debugging support, and performance optimizations throughout VTIL-Core.

**Sources:** [VTIL-Common/util/type_helpers.hpp:40-42](), [VTIL-Common/io/formatting.hpp:40-44]()

---

