<!-- source: DeepWiki mcp.deepwiki.com · repo 0xeb/libghidra · extra page Arch Adapter, Decompiler Pool and Symbols · fetched 2026-11-16 -->

# Arch Adapter, Decompiler Pool and Symbols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cpp/src/local_arch_adapter.cpp](cpp/src/local_arch_adapter.cpp)
- [cpp/src/symbol_entry.hpp](cpp/src/symbol_entry.hpp)

</details>



## Purpose and Scope

This page documents the internal implementation of the local offline client architecture within libghidra. It covers `cpp/src/local_arch_adapter.cpp` and `cpp/src/symbol_entry.hpp`, detailing address space normalization, exception handling, datatype mapping, symbol storage downcasting, namespace scoping, decompiler pool parallelism, and test hook infrastructure.

Sources: `cpp/src/local_arch_adapter.cpp:1-40`, `cpp/src/symbol_entry.hpp:1-25`

---

## Local Architecture Adapter (`local_arch_adapter.cpp`)

The local architecture adapter acts as the bridge between high-level client requests and the underlying Ghidra decompiler and database subsystems. It implements address space scanning, exception translation, datatype reflection, and local variable identification.

### Range Normalization and Address Sentinels
Range-based listing and instruction sweeps rely on `normalize_range_end` to handle sentinel values. A `range_end` of `0` is treated as an unbounded sweep represented by `kAllRangeEnd` (`UINT64_MAX`), preventing zero-bound mismatches against the upstream Ghidra engine.

```cpp
// cpp/src/local_arch_adapter.cpp
constexpr std::uint64_t kAllRangeEnd = UINT64_MAX;

std::uint64_t normalize_range_end(std::uint64_t range_end) {
  return range_end == 0 ? kAllRangeEnd : range_end;
}
```

Sources: `cpp/src/local_arch_adapter.cpp:43-54`

### Exception Translation
Ghidra decompiler engine routines throw low-level engine exceptions such as `RecovError` and `LowlevelError` which do not inherit from `std::exception`. The helper function `describe_current_exception` safely inspects active exceptions inside `catch` blocks and retrieves their explanation strings.

```cpp
std::string describe_current_exception() {
  try {
    throw;
  } catch (const RecovError& e) {
    return e.explain;
  } catch (const LowlevelError& e) {
    return e.explain;
  } catch (const std::exception& e) {
    return e.what();
  } catch (...) {
    return "unknown exception";
  }
}
```

Sources: `cpp/src/local_arch_adapter.cpp:62-80`

### Stack Offset Parsing and Local ID Resolution
Local variables use identifier strings structured as `local:Stack[<off>]`. The helper `parse_stack_offset_from_local_id` extracts signed offsets while tolerating surrounding whitespace and trailing suffixes (such as size or first-use markers). `local_id_resolves` uses exact matching, stack offset evaluation, and plain name matching to resolve client queries against enumeration records.

Sources: `cpp/src/local_arch_adapter.cpp:90-139`

### Datatype Reflection Helpers
`type_kind` and `type_length` interrogate Ghidra `Datatype` instances to resolve type metadata:
* `type_kind`: Inspects typedef wrappers via `getTypedef()`, checks enum flags, and maps metatypes (`TYPE_STRUCT`, `TYPE_UNION`, `TYPE_PTR`, `TYPE_ARRAY`, `TYPE_CODE`) to category strings.
* `type_length`: Resolves byte sizes, returning `-1` for un-sized function definitions and enforcing a minimum size of `1` for empty composites.

Sources: `cpp/src/local_arch_adapter.cpp:156-190`

Sources: `cpp/src/local_arch_adapter.cpp:41-193`

---

## Symbol Entry Storage and Scoping (`symbol_entry.hpp`)

Ghidra separates symbol storage into address-mapped entries (`MapEntry`) and dynamic hash-identified entries (`DynamicEntry`). The header `symbol_entry.hpp` provides type-safe downcasting helpers and hierarchical scope navigation.

### Type-Safe Downcasting
Instead of relying on sentinel values (such as invalid addresses or zero hashes), storage kind is encoded via C++ inheritance. The inline helpers `as_map_entry` and `as_dynamic_entry` perform safe `dynamic_cast` operations.

```cpp
inline const ghidra::MapEntry* as_map_entry(const ghidra::SymbolEntry* entry) {
  return entry ? dynamic_cast<const ghidra::MapEntry*>(entry) : nullptr;
}

inline const ghidra::DynamicEntry* as_dynamic_entry(
    const ghidra::SymbolEntry* entry) {
  return entry ? dynamic_cast<const ghidra::DynamicEntry*>(entry) : nullptr;
}
```

Sources: `cpp/src/symbol_entry.hpp:24-36`

### Namespace Scoping and Address Mapping
* `for_each_namespace_scope`: Recursively traverses scope trees starting from the global scope, skipping function-local `ScopeLocal` scopes where local variables reside.
* `find_addr_any_scope`: Locates a symbol entry starting at a specific address across any enclosing namespace scope using `Database::mapScope`.
* `namespace_path`: Formats scope hierarchies into `::`-separated namespace strings (defaulting to `"Global"` for root scopes).

Sources: `cpp/src/symbol_entry.hpp:37-68`

Sources: `cpp/src/symbol_entry.hpp:1-70`

---

## Decompiler Pool Parallelism

The local client uses a decompiler pool pattern to execute decompilation tasks concurrently. Because Ghidra's decompiler architecture involves mutable state per analysis pass, instances are pooled to isolate concurrent worker threads while preventing race conditions over shared program databases.

Sources: `cpp/src/local_arch_adapter.cpp:1-29`

---

## Local Test Hooks

When compiled with `LIBGHIDRA_LOCAL_TEST_HOOKS`, the local backend exposes hook variables to facilitate offline integration testing and fault injection.

```cpp
#ifdef LIBGHIDRA_LOCAL_TEST_HOOKS
namespace testhooks {
void (*post_decompile_fault)() = nullptr;
int analysis_clear_count = 0;
}  // namespace testhooks
#endif
```

Sources: `cpp/src/local_arch_adapter.cpp:26-39`

---

## Architecture Flow and Code Mappings

### Diagram: Natural Language Space to Code Entity Space (Symbols & Scopes)
The following diagram connects conceptual symbol management ideas to their exact implementations in `symbol_entry.hpp`.

```mermaid
graph TD
    A["GlobalScopeTraversal"] -->|Calls| B["for_each_namespace_scope"]
    C["AddressMappedLookup"] -->|Calls| D["find_addr_any_scope"]
    E["SymbolStorageDiscriminator"] -->|Uses| F["as_map_entry"]
    E -->|Uses| G["as_dynamic_entry"]
    H["NamespacePathFormatter"] -->|Calls| I["namespace_path"]

    subgraph "cpp/src/symbol_entry.hpp"
        B
        D
        F
        G
        I
    end
```

Sources: `cpp/src/symbol_entry.hpp:24-68`

### Diagram: Natural Language Space to Code Entity Space (Arch Adapter & Exceptions)
This diagram maps local adapter routines and error handling constructs to their definitions in `local_arch_adapter.cpp`.

```mermaid
graph TD
    A["RangeNormalization"] -->|Defines| B["normalize_range_end"]
    C["ExceptionTranslation"] -->|Defines| D["describe_current_exception"]
    E["StackOffsetExtraction"] -->|Defines| F["parse_stack_offset_from_local_id"]
    G["DatatypeReflection"] -->|Defines| H["type_kind"]
    G -->|Defines| I["type_length"]
    J["TestingHooks"] -->|Defines| K["testhooks::post_decompile_fault"]

    subgraph "cpp/src/local_arch_adapter.cpp"
        B
        D
        F
        H
        I
        K
    end
```

Sources: `cpp/src/local_arch_adapter.cpp:43-190`

---

