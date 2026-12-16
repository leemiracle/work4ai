<!-- source: DeepWiki mcp.deepwiki.com · repo skypjack/entt · page 6 Core Utilities · fetched 2026-11-12 -->

# Core Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/md/core.md
- src/entt/config/config.h
- src/entt/core/any.hpp
- src/entt/core/hashed_string.hpp
- src/entt/core/type_info.hpp
- src/entt/core/type_traits.hpp
- src/entt/entity/entity.hpp
- test/entt/core/any.cpp
- test/entt/core/hashed_string.cpp
- test/entt/core/type_info.cpp
- test/entt/core/type_traits.cpp
- test/entt/entity/entity.cpp
- test/example/custom_identifier.cpp

</details>



The Core Utilities system provides fundamental infrastructure that supports the entire EnTT framework. This includes type identification and hashing systems, compile-time string utilities, configuration management, and foundational data structures. These utilities enable compile-time type operations, runtime type introspection, and efficient resource management throughout the library.

For information about meta-programming type traits used specifically for entity identifiers, see [Type System](#6.1). For runtime reflection capabilities, see [Meta Reflection System](#4). For signal handling and event systems, see [Signal and Event System](#5).

## Type Identification System

EnTT's type identification system provides both compile-time and runtime mechanisms for uniquely identifying C++ types. This system forms the backbone of the ECS's component storage and retrieval mechanisms.

### Type System Architecture

```mermaid
graph TB
    subgraph "Compile-Time Type Operations"
        TYPE_INDEX["type_index&lt;Type&gt;"<br/>"Sequential identifier generation"]
        TYPE_HASH["type_hash&lt;Type&gt;"<br/>"Hash-based type identification"]
        TYPE_NAME["type_name&lt;Type&gt;"<br/>"Human-readable type names"]
    end
    
    subgraph "Runtime Type Information"
        TYPE_INFO["type_info"<br/>"Unified type descriptor"]
        TYPE_ID_FUNC["type_id&lt;Type&gt;()"<br/>"Global type info instances"]
    end
    
    subgraph "Internal Implementation"
        INTERNAL_INDEX["internal::type_index"<br/>"Global counter management"]
        PRETTY_FUNCTION["ENTT_PRETTY_FUNCTION"<br/>"Compiler-specific introspection"]
        STRIPPED_NAME["stripped_type_name&lt;Type&gt;"<br/>"Name extraction from signatures"]
    end
    
    TYPE_INDEX --> INTERNAL_INDEX
    TYPE_HASH --> PRETTY_FUNCTION
    TYPE_NAME --> STRIPPED_NAME
    TYPE_INFO --> TYPE_INDEX
    TYPE_INFO --> TYPE_HASH
    TYPE_INFO --> TYPE_NAME
    TYPE_ID_FUNC --> TYPE_INFO
    
    STRIPPED_NAME --> PRETTY_FUNCTION
```

Sources: [src/entt/core/type_info.hpp:75-278]()

The `type_info` struct serves as a unified descriptor that combines sequential indexing, hash-based identification, and human-readable names for any type. It automatically strips cv-qualifiers and reference types to ensure consistent identification across different type contexts.

### Type Index Generation

```mermaid
graph LR
    subgraph "Sequential ID Generation"
        GLOBAL_COUNTER["internal::type_index::next()"<br/>"Atomic counter increment"]
        STATIC_STORAGE["static const id_type value"<br/>"Per-type storage"]
    end
    
    subgraph "Type-Specific Access"
        TYPE_INDEX_T["type_index&lt;int&gt;::value()"<br/>"Returns: 42"]
        TYPE_INDEX_U["type_index&lt;char&gt;::value()"<br/>"Returns: 43"]
    end
    
    GLOBAL_COUNTER --> STATIC_STORAGE
    STATIC_STORAGE --> TYPE_INDEX_T
    STATIC_STORAGE --> TYPE_INDEX_U
```

Sources: [src/entt/core/type_info.hpp:17-22](), [src/entt/core/type_info.hpp:79-94]()

The `type_index<Type>` template generates unique sequential identifiers for each type. The implementation uses a global atomic counter managed by `internal::type_index::next()` to ensure thread-safe ID assignment. Each type's ID is stored in static storage, ensuring consistent values across program execution.

### Hash-Based Type Identification

The `type_hash<Type>` system provides compile-time type hashing when compiler introspection is available, falling back to sequential IDs otherwise. This enables efficient type lookups in hash-based containers.

| Compiler Support | Hash Method | Implementation |
|------------------|-------------|----------------|
| GCC/Clang | `__PRETTY_FUNCTION__` | FNV-1a hash of mangled name |
| MSVC | `__FUNCSIG__` | FNV-1a hash of function signature |
| Others | Sequential fallback | Uses `type_index<Type>::value()` |

Sources: [src/entt/core/type_info.hpp:100-119](), [src/entt/config/config.h:87-95]()

### Type Name Extraction

```mermaid
graph TB
    subgraph "Compiler-Specific Extraction"
        PRETTY_FUNC["ENTT_PRETTY_FUNCTION"<br/>"__PRETTY_FUNCTION__ or __FUNCSIG__"]
        FIND_PREFIX["find_first_of(ENTT_PRETTY_FUNCTION_PREFIX)"<br/>"Locate type name start"]
        FIND_SUFFIX["find_last_of(ENTT_PRETTY_FUNCTION_SUFFIX)"<br/>"Locate type name end"]
    end
    
    subgraph "Name Processing"
        STRIPPED["stripped_type_name&lt;Type&gt;()"<br/>"Extract substring"]
        CONSTEXPR_PATH["constexpr path"<br/>"Compile-time extraction"]
        RUNTIME_PATH["runtime path"<br/>"Static storage caching"]
    end
    
    PRETTY_FUNC --> FIND_PREFIX
    FIND_PREFIX --> FIND_SUFFIX
    FIND_SUFFIX --> STRIPPED
    STRIPPED --> CONSTEXPR_PATH
    STRIPPED --> RUNTIME_PATH
```

Sources: [src/entt/core/type_info.hpp:25-31](), [src/entt/core/type_info.hpp:34-55]()

The type name extraction system parses compiler-generated function signatures to extract clean type names. It handles both compile-time constant expressions and runtime scenarios with static caching for performance.

## Hashed String System

The hashed string system provides zero-overhead compile-time string hashing using the FNV-1a algorithm. This enables efficient string-based lookups with minimal runtime cost.

### Hashed String Architecture

```mermaid
graph TB
    subgraph "FNV-1a Algorithm Parameters"
        FNV_PARAMS_32["fnv_1a_params&lt;uint32_t&gt;"<br/>"offset: 2166136261"<br/>"prime: 16777619"]
        FNV_PARAMS_64["fnv_1a_params&lt;uint64_t&gt;"<br/>"offset: 14695981039346656037"<br/>"prime: 1099511628211"]
    end
    
    subgraph "Basic Implementation"
        BASIC_HASHED["basic_hashed_string&lt;Char&gt;"<br/>"Template base class"]
        INTERNAL_BASE["internal::basic_hashed_string&lt;Char&gt;"<br/>"Storage: repr, hash, length"]
    end
    
    subgraph "Type Aliases"
        HASHED_STRING["hashed_string"<br/>"basic_hashed_string&lt;char&gt;"]
        HASHED_WSTRING["hashed_wstring"<br/>"basic_hashed_string&lt;wchar_t&gt;"]
    end
    
    subgraph "Compile-Time Literals"
        LITERAL_HS["operator\"\"_hs"<br/>"\"hello\"_hs"]
        LITERAL_HWS["operator\"\"_hws"<br/>"L\"hello\"_hws"]
    end
    
    BASIC_HASHED --> INTERNAL_BASE
    BASIC_HASHED --> FNV_PARAMS_32
    BASIC_HASHED --> FNV_PARAMS_64
    HASHED_STRING --> BASIC_HASHED
    HASHED_WSTRING --> BASIC_HASHED
    LITERAL_HS --> HASHED_STRING
    LITERAL_HWS --> HASHED_WSTRING
```

Sources: [src/entt/core/hashed_string.hpp:13-40](), [src/entt/core/hashed_string.hpp:57-197](), [src/entt/core/hashed_string.hpp:294-313]()

### Hash Computation Process

The FNV-1a algorithm implementation iterates through each character, applying XOR and multiplication operations to produce a consistent hash value:

```mermaid
graph LR
    subgraph "Hash Computation Flow"
        INIT["Initialize with FNV offset"]
        CHAR["For each character"]
        XOR["hash ^= char"]
        MULT["hash *= FNV prime"]
        NEXT["Next character"]
    end
    
    INIT --> CHAR
    CHAR --> XOR
    XOR --> MULT
    MULT --> NEXT
    NEXT --> CHAR
```

Sources: [src/entt/core/hashed_string.hpp:118-159]()

The `basic_hashed_string` class supports multiple construction patterns:
- Array literals: `hashed_string{"literal"}`
- String view with length: `hashed_string{ptr, length}`
- Explicit wrapper: `hashed_string{const_wrapper{ptr}}`
- User-defined literals: `"text"_hs` and `L"text"_hws`

## Configuration System

The configuration system manages compile-time options and platform-specific adaptations across the entire EnTT framework.

### Configuration Options

| Macro | Default | Purpose |
|-------|---------|---------|
| `ENTT_ID_TYPE` | `std::uint32_t` | Base type for entity and type identifiers |
| `ENTT_SPARSE_PAGE` | 4096 | Page size for sparse set structures |
| `ENTT_PACKED_PAGE` | 1024 | Page size for packed arrays |
| `ENTT_USE_ATOMIC` | undefined | Enable atomic operations for thread safety |
| `ENTT_DISABLE_ASSERT` | undefined | Disable assertion macros |
| `ENTT_NO_ETO` | undefined | Disable Empty Type Optimization |
| `ENTT_STANDARD_CPP` | undefined | Disable compiler-specific extensions |

Sources: [src/entt/config/config.h:39-96]()

### Exception and Assertion Handling

The configuration system provides conditional compilation for exception handling and assertions:

```mermaid
graph TB
    subgraph "Exception Handling"
        CPP_EXCEPTIONS["__cpp_exceptions defined"]
        ENTT_NOEXCEPTION["ENTT_NOEXCEPTION defined"]
        THROW_ENABLED["ENTT_THROW = throw"]
        THROW_DISABLED["ENTT_THROW = (empty)"]
    end
    
    subgraph "Assertion System"
        DISABLE_ASSERT["ENTT_DISABLE_ASSERT"]
        ASSERT_ENABLED["ENTT_ASSERT(condition, msg)"]
        ASSERT_DISABLED["ENTT_ASSERT = (void(0))"]
    end
    
    CPP_EXCEPTIONS --> THROW_ENABLED
    ENTT_NOEXCEPTION --> THROW_DISABLED
    DISABLE_ASSERT --> ASSERT_DISABLED
    ASSERT_DISABLED -.-> ASSERT_ENABLED
```

Sources: [src/entt/config/config.h:8-18](), [src/entt/config/config.h:54-67]()

## Integration with ECS System

The core utilities integrate seamlessly with EnTT's ECS architecture to provide type-safe component management and efficient entity operations.

### Type System Integration Points

```mermaid
graph TB
    subgraph "ECS Components"
        REGISTRY["basic_registry"]
        STORAGE["basic_storage&lt;Component&gt;"]
        SPARSE_SET["basic_sparse_set"]
    end
    
    subgraph "Type Utilities"
        TYPE_INFO_COMP["type_info for Component types"]
        TYPE_ID_COMP["type_id&lt;Component&gt;()"]
        HASHED_KEYS["hashed_string keys"]
    end
    
    subgraph "Runtime Operations"
        COMPONENT_LOOKUP["Component type lookup"]
        STORAGE_SELECTION["Storage container selection"]
        TYPE_ERASURE_SUPPORT["Meta system integration"]
    end
    
    REGISTRY --> TYPE_INFO_COMP
    STORAGE --> TYPE_ID_COMP
    SPARSE_SET --> HASHED_KEYS
    TYPE_INFO_COMP --> COMPONENT_LOOKUP
    TYPE_ID_COMP --> STORAGE_SELECTION
    HASHED_KEYS --> TYPE_ERASURE_SUPPORT
```

Sources: [src/entt/core/type_info.hpp:259-274]()

The `type_id<Type>()` function provides global access to consistent `type_info` instances, ensuring that component types are identified uniformly across the entire ECS system. This enables the registry to maintain type-safe storage containers while supporting both compile-time and runtime component access patterns.

---

