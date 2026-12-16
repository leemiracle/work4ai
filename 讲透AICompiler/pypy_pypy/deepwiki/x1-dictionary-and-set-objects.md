<!-- source: DeepWiki mcp.deepwiki.com · repo pypy/pypy · extra page Dictionary and Set Objects · fetched 2026-11-17 -->

# Dictionary and Set Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypy/objspace/std/callmethod.py](pypy/objspace/std/callmethod.py)
- [pypy/objspace/std/celldict.py](pypy/objspace/std/celldict.py)
- [pypy/objspace/std/dictmultiobject.py](pypy/objspace/std/dictmultiobject.py)
- [pypy/objspace/std/dictproxyobject.py](pypy/objspace/std/dictproxyobject.py)
- [pypy/objspace/std/kwargsdict.py](pypy/objspace/std/kwargsdict.py)
- [pypy/objspace/std/mapdict.py](pypy/objspace/std/mapdict.py)
- [pypy/objspace/std/setobject.py](pypy/objspace/std/setobject.py)
- [pypy/objspace/std/test/test_celldict.py](pypy/objspace/std/test/test_celldict.py)
- [pypy/objspace/std/test/test_dictmultiobject.py](pypy/objspace/std/test/test_dictmultiobject.py)
- [pypy/objspace/std/test/test_dictproxy.py](pypy/objspace/std/test/test_dictproxy.py)
- [pypy/objspace/std/test/test_kwargsdict.py](pypy/objspace/std/test/test_kwargsdict.py)
- [pypy/objspace/std/test/test_mapdict.py](pypy/objspace/std/test/test_mapdict.py)
- [pypy/objspace/std/test/test_setobject.py](pypy/objspace/std/test/test_setobject.py)
- [pypy/objspace/std/test/test_setstrategies.py](pypy/objspace/std/test/test_setstrategies.py)

</details>



This page explains how PyPy implements Python's `dict`, `set`, and `frozenset` types using the strategy pattern for optimized storage. The strategy pattern allows PyPy to dynamically switch between specialized storage representations based on the actual types of keys and elements being stored, enabling significant performance improvements for common cases.

For information about list implementations, see [2.3.1](#2.3.1). For string type implementations, see [2.3.3](#2.3.3). For the MapDict system used for instance attributes, additional details can be found in this document under the MapDict section.

## Core Dictionary Classes

PyPy's dictionary implementation is based on a hierarchy of classes that separate the dictionary interface from the underlying storage strategy.

```mermaid
graph TB
    W_Root["W_Root<br/>(base for all wrapped objects)"]
    W_DictMultiObject["W_DictMultiObject<br/>(abstract base class)"]
    W_DictObject["W_DictObject<br/>(regular dict)"]
    W_ModuleDictObject["W_ModuleDictObject<br/>(module __dict__)"]
    DictStrategy["DictStrategy<br/>(abstract strategy)"]
    
    W_Root --> W_DictMultiObject
    W_DictMultiObject --> W_DictObject
    W_DictMultiObject --> W_ModuleDictObject
    
    W_DictObject -->|"uses"| DictStrategy
    W_ModuleDictObject -->|"uses"| DictStrategy
    
    subgraph "Storage Strategies"
        EmptyDictStrategy["EmptyDictStrategy"]
        BytesDictStrategy["BytesDictStrategy<br/>(byte string keys)"]
        UnicodeDictStrategy["UnicodeDictStrategy<br/>(unicode keys)"]
        IntDictStrategy["IntDictStrategy<br/>(integer keys)"]
        ObjectDictStrategy["ObjectDictStrategy<br/>(mixed/object keys)"]
        IdentityDictStrategy["IdentityDictStrategy<br/>(identity-based)"]
        MapDictStrategy["MapDictStrategy<br/>(instance attributes)"]
        ModuleDictStrategy["ModuleDictStrategy<br/>(module globals)"]
    end
    
    DictStrategy --> EmptyDictStrategy
    DictStrategy --> BytesDictStrategy
    DictStrategy --> UnicodeDictStrategy
    DictStrategy --> IntDictStrategy
    DictStrategy --> ObjectDictStrategy
    DictStrategy --> IdentityDictStrategy
    DictStrategy --> MapDictStrategy
    DictStrategy --> ModuleDictStrategy
```

**Sources:** [pypy/objspace/std/dictmultiobject.py:45-89](), [pypy/objspace/std/dictmultiobject.py:354-384](), [pypy/objspace/std/dictmultiobject.py:506-689]()

### W_DictMultiObject and W_DictObject

`W_DictMultiObject` is the abstract base class that defines the dictionary interface at [pypy/objspace/std/dictmultiobject.py:45-353](). It stores the object space reference and `dstorage` (erased storage), and delegates all operations to a `DictStrategy` object. Key methods include:
- `get_strategy()` / `set_strategy()`: Access the current strategy
- `getitem()`, `setitem()`, `delitem()`: Item access operations
- `length()`: Dictionary size
- `iterkeys()`, `itervalues()`, `iteritems()`: Create iterators

The static method `allocate_and_init_instance()` at [pypy/objspace/std/dictmultiobject.py:56-89]() creates dictionary instances with the appropriate initial strategy based on usage context (module dict, instance dict, kwargs dict, or regular dict).

`W_DictObject` at [pypy/objspace/std/dictmultiobject.py:354-367]() is the concrete implementation for regular dictionaries, storing the strategy in the `dstrategy` field. `W_ModuleDictObject` at [pypy/objspace/std/dictmultiobject.py:369-392]() is a specialized variant for module dictionaries that stores the strategy as a quasi-immutable field (`mstrategy`) to enable better JIT optimization.

**Sources:** [pypy/objspace/std/dictmultiobject.py:45-106](), [pypy/objspace/std/dictmultiobject.py:354-367](), [pypy/objspace/std/dictmultiobject.py:369-392]()

### Dictionary Strategy Pattern

The strategy pattern implementation consists of a base `DictStrategy` class and multiple concrete strategies. Each strategy handles a specific storage representation optimized for particular key types:

| Strategy | Description | Storage Type | Use Case |
|----------|-------------|--------------|----------|
| `EmptyDictStrategy` | Empty dictionaries | None | Initial state of new dicts |
| `BytesDictStrategy` | Byte string keys | `r_dict(str, W_Root)` | String-keyed dicts (Python 2 str) |
| `UnicodeDictStrategy` | Unicode string keys | `r_dict(unicode, W_Root)` | String-keyed dicts (Python 3 str) |
| `IntDictStrategy` | Integer keys | `r_dict(int, W_Root)` | Integer-keyed dicts |
| `ObjectDictStrategy` | Mixed/object keys | `r_dict(W_Root, W_Root)` | General-purpose fallback |
| `IdentityDictStrategy` | Identity-based comparison | `r_dict(W_Root, W_Root)` | Keys compared by identity |
| `MapDictStrategy` | Instance attributes | See MapDict section | Instance `__dict__` |
| `ModuleDictStrategy` | Module globals | `dict(str, cell)` | Module `__dict__` |
| `KwargsDictStrategy` | Keyword arguments | `(list[str], list[W_Root])` | Function `**kwargs` |

**Sources:** [pypy/objspace/std/dictmultiobject.py:506-721](), [pypy/objspace/std/dictmultiobject.py:724-845]()

## Dictionary Strategy Switching

Strategies automatically switch when operations require a more general representation. The following diagram shows the typical strategy transitions:

```mermaid
graph TB
    Empty["EmptyDictStrategy"]
    Bytes["BytesDictStrategy"]
    Unicode["UnicodeDictStrategy"]
    Int["IntDictStrategy"]
    Identity["IdentityDictStrategy"]
    Object["ObjectDictStrategy"]
    
    Empty -->|"setitem with<br/>byte string key"| Bytes
    Empty -->|"setitem with<br/>unicode key"| Unicode
    Empty -->|"setitem with<br/>int key"| Int
    Empty -->|"setitem with<br/>identity type"| Identity
    Empty -->|"setitem with<br/>other type"| Object
    
    Bytes -->|"setitem with<br/>non-string key"| Object
    Unicode -->|"setitem with<br/>non-unicode key"| Object
    Int -->|"setitem with<br/>non-int key"| Object
    Identity -->|"setitem with<br/>wrong type"| Object
```

**Sources:** [pypy/objspace/std/dictmultiobject.py:732-776]()

### Strategy Selection Logic

The `EmptyDictStrategy.switch_to_correct_strategy()` method at [pypy/objspace/std/dictmultiobject.py:732-746]() selects the appropriate specialized strategy based on the key type:

1. **Type Check**: Examines `type(w_key)` of the first key being inserted
2. **String Keys**: Calls `switch_to_bytes_strategy()` for `space.StringObjectCls` or `switch_to_unicode_strategy()` for `space.UnicodeObjectCls`
3. **Integer Keys**: Calls `switch_to_int_strategy()` if `space.is_w(w_type, space.w_int)`
4. **Identity Comparison**: Calls `switch_to_identity_strategy()` if `w_type.compares_by_identity()`
5. **Fallback**: Calls `switch_to_object_strategy()` for all other cases

Each switch method at [pypy/objspace/std/dictmultiobject.py:747-776]() creates the target strategy, gets empty storage, and updates the dictionary's `strategy` and `dstorage` fields.

Once specialized, a strategy switches to `ObjectDictStrategy` when `setitem()`, `getitem()`, or other operations encounter an incompatible key type. The switch is triggered by calling the current strategy's `switch_to_object_strategy()` method.

**Sources:** [pypy/objspace/std/dictmultiobject.py:732-776]()

### Method Indirection

The `W_DictMultiObject` class uses a method indirection pattern to delegate operations to strategies. The function `_add_indirections()` at [pypy/objspace/std/dictmultiobject.py:396-413]() dynamically creates methods on `W_DictMultiObject` that forward to strategy methods:

```python
dict_methods = "getitem getitem_str setitem setdefault \
                popitem delitem clear copy \
                length w_keys values items \
                iterkeys itervalues iteritems \
                listview_bytes listview_ascii listview_int \
                view_as_kwargs".split()

def make_method(method):
    def f(self, *args):
        return getattr(self.get_strategy(), method)(self, *args)
    f.func_name = method
    return f
```

This allows the dictionary to call `w_dict.getitem(w_key)` which automatically delegates to `w_dict.get_strategy().getitem(w_dict, w_key)`. Each indirection method retrieves the current strategy and forwards the call with the dictionary instance as the first argument.

**Sources:** [pypy/objspace/std/dictmultiobject.py:396-413]()

## MapDictStrategy for Instance Attributes

`MapDictStrategy` is a specialized strategy for instance `__dict__` attributes that uses attribute maps to optimize memory usage and enable JIT optimizations.

### Attribute Maps and Terminators

Instead of storing attributes in a dictionary per instance, MapDict uses a shared attribute map structure defined by the `AbstractAttribute` class hierarchy at [pypy/objspace/std/mapdict.py:39-256]():

```mermaid
graph LR
    Instance1["Instance 1<br/>storage: [value_a, value_b]"]
    Instance2["Instance 2<br/>storage: [value_a, value_b]"]
    
    Map["PlainAttribute 'b'<br/>storageindex=1"]
    Map2["PlainAttribute 'a'<br/>storageindex=0"]
    Term["DictTerminator<br/>(class reference)"]
    
    Instance1 -->|"map"| Map
    Instance2 -->|"map"| Map
    Map -->|"back"| Map2
    Map2 -->|"back"| Term
```

Each `PlainAttribute` node at [pypy/objspace/std/mapdict.py:368-467]() in the map chain represents one attribute with:
- `name`: The attribute name (immutable field)
- `attrkind`: Distinguishes DICT (instance `__dict__`), SPECIAL (e.g., `__weakref__`), or SLOTS_STARTING_FROM (slot attributes)
- `storageindex`: Index in the instance's storage array
- `back`: Link to the previous attribute in the chain
- `ever_mutated`: Flag tracking whether the attribute was ever modified (for JIT optimization)
- `order`: Insertion order for map sharing

The chain terminates at a `Terminator` object at [pypy/objspace/std/mapdict.py:258-303]() that holds the class reference (`w_cls`). Subclasses include `DictTerminator`, `NoDictTerminator` (for `__slots__` classes), and `DevolvedDictTerminator` (for dicts that switched to regular dict storage).

**Sources:** [pypy/objspace/std/mapdict.py:39-256](), [pypy/objspace/std/mapdict.py:258-367](), [pypy/objspace/std/mapdict.py:368-467]()

### Map Sharing and Reordering

Multiple instances of the same class share attribute maps when they have the same attributes in any order. The `_reorder_and_add()` method at [pypy/objspace/std/mapdict.py:184-241]() implements the reordering algorithm to ensure map sharing:

1. **Insertion**: When adding attribute `name` to an instance with map `M`, call `add_attr()`
2. **Search**: `_find_branch_to_move_into()` at [pypy/objspace/std/mapdict.py:156-178]() walks up the map chain checking each node's `cache_attrs` to find if any ancestor already has `name` as a child
3. **Reorder**: If found, temporarily remove attributes from `M` down to that point (storing them in a stack), switch to the branch with `name` via `_switch_map_and_write_storage()`, then recursively re-add the removed attributes
4. **Result**: Instances with the same attributes end up with the same map, regardless of insertion order

The algorithm uses cached attribute holders at [pypy/objspace/std/mapdict.py:599-623]() to avoid recreating map nodes. The `CachedAttributeHolder` stores potential child attributes and their order numbers to enable efficient branching.

**Sources:** [pypy/objspace/std/mapdict.py:156-241](), [pypy/objspace/std/mapdict.py:599-623]()

### Attribute Caching

MapDict uses a cache (`MapAttrCache`) to speed up attribute lookups. The cache maps `(map_object, attribute_name, attrkind)` tuples to `PlainAttribute` nodes. This avoids walking the chain on every lookup.

**Sources:** [pypy/objspace/std/mapdict.py:74-110](), [pypy/objspace/std/mapdict.py:625-647]()

### Unboxed Storage

For type-stable numeric attributes, MapDict can store unboxed integers or floats in arrays rather than wrapped objects:

```mermaid
graph TB
    Instance["Instance<br/>storage[0]: erase_item(w_value_a)<br/>storage[1]: erase_unboxed([42, 3.14])"]
    
    Map1["UnboxedPlainAttribute 'y'<br/>storageindex=1, listindex=1<br/>typ=FloatObjectCls"]
    Map2["UnboxedPlainAttribute 'x'<br/>storageindex=1, listindex=0<br/>typ=IntObjectCls"]
    Map3["PlainAttribute 'a'<br/>storageindex=0"]
    
    Instance -->|"map"| Map1
    Map1 -->|"back"| Map2
    Map2 -->|"back"| Map3
```

When a type-stable numeric attribute is detected, an `UnboxedPlainAttribute` is used instead of `PlainAttribute`. The unboxed values are stored in a list at a single storage index.

**Sources:** [pypy/objspace/std/mapdict.py:469-597](), [pypy/objspace/std/mapdict.py:23-24]()

## ModuleDictStrategy for Module Globals

`ModuleDictStrategy` optimizes module global variable access using cells and version tags.

### Cells and Version Tags

Module dictionaries use a two-level indirection:
- **Direct Values**: Simple values stored directly (no cell)
- **Mutable Cells**: Frequently mutated values wrapped in `MutableCell` objects
- **Version Tag**: A quasi-immutable version tag that changes when the dictionary structure changes

```mermaid
graph LR
    ModuleDict["Module __dict__<br/>ModuleDictStrategy"]
    Storage["storage: dict[str, cell]"]
    
    ModuleDict --> Storage
    
    Storage -->|"key: 'CONST'"| DirectValue["w_value<br/>(no cell)"]
    Storage -->|"key: 'var'"| Cell["ObjectMutableCell<br/>w_value"]
    
    ModuleDict -.->|"version tag"| VersionTag["VersionTag<br/>(for cache invalidation)"]
```

When a value is written once, it's stored directly. On the second write to the same key, a `MutableCell` is created to reduce version tag changes.

**Sources:** [pypy/objspace/std/celldict.py:27-93](), [pypy/objspace/std/typeobject.py:16-43]()

### Global Variable Caching

`ModuleDictStrategy` provides `get_global_cache()` which returns a `GlobalCache` object. This cache integrates with the bytecode interpreter for fast global lookups:

1. **Cache Lookup**: Check if global is in module dict cache
2. **Builtin Fallback**: If not found, check builtin dict cache
3. **Version Validation**: Caches are invalidated when version tags change

The JIT can eliminate cache checks when the version tag is constant.

**Sources:** [pypy/objspace/std/celldict.py:199-226](), [pypy/objspace/std/celldict.py:232-294]()

## Core Set Classes

PyPy's set implementation mirrors the dictionary structure with a strategy pattern:

```mermaid
graph TB
    W_Root2["W_Root"]
    W_BaseSetObject["W_BaseSetObject<br/>(abstract base class)"]
    W_SetObject["W_SetObject<br/>(mutable set)"]
    W_FrozensetObject["W_FrozensetObject<br/>(immutable frozenset)"]
    SetStrategy["SetStrategy<br/>(abstract strategy)"]
    
    W_Root2 --> W_BaseSetObject
    W_BaseSetObject --> W_SetObject
    W_BaseSetObject --> W_FrozensetObject
    
    W_SetObject -->|"uses"| SetStrategy
    W_FrozensetObject -->|"uses"| SetStrategy
    
    subgraph "Set Storage Strategies"
        EmptySetStrategy["EmptySetStrategy"]
        IntegerSetStrategy["IntegerSetStrategy<br/>(integer elements)"]
        BytesSetStrategy["BytesSetStrategy<br/>(byte string elements)"]
        AsciiSetStrategy["AsciiSetStrategy<br/>(ASCII unicode elements)"]
        ObjectSetStrategy["ObjectSetStrategy<br/>(mixed/object elements)"]
        IdentitySetStrategy["IdentitySetStrategy<br/>(identity-based)"]
    end
    
    SetStrategy --> EmptySetStrategy
    SetStrategy --> IntegerSetStrategy
    SetStrategy --> BytesSetStrategy
    SetStrategy --> AsciiSetStrategy
    SetStrategy --> ObjectSetStrategy
    SetStrategy --> IdentitySetStrategy
```

**Sources:** [pypy/objspace/std/setobject.py:21-157](), [pypy/objspace/std/setobject.py:410-533](), [pypy/objspace/std/setobject.py:596-708]()

### W_BaseSetObject

`W_BaseSetObject` provides the common interface for both sets and frozensets. It stores:
- `strategy`: The current `SetStrategy` instance
- `sstorage`: Erased storage managed by the strategy

The class delegates operations like `add()`, `remove()`, `has_key()`, `length()`, etc. to the strategy.

**Sources:** [pypy/objspace/std/setobject.py:21-157]()

### W_SetObject and W_FrozensetObject

`W_SetObject` adds mutating operations (`add`, `discard`, `clear`, `update`, etc.) to the base set interface. `W_FrozensetObject` is immutable and implements `__hash__()` to allow frozensets to be used as dictionary keys or set elements.

Frozensets with length 0 are unique-ified for memory efficiency - all empty frozensets share the same identity.

**Sources:** [pypy/objspace/std/setobject.py:410-533](), [pypy/objspace/std/setobject.py:596-708]()

## Set Strategy Pattern

Set strategies follow the same pattern as dictionary strategies but operate on elements rather than key-value pairs:

### Set Strategy Types

| Strategy | Description | Storage Type | Use Case |
|----------|-------------|--------------|----------|
| `EmptySetStrategy` | Empty sets | None | Initial state |
| `IntegerSetStrategy` | Integer elements | `r_dict(int, None)` | Sets of integers |
| `BytesSetStrategy` | Byte string elements | `r_dict(str, None)` | Sets of byte strings |
| `AsciiSetStrategy` | ASCII unicode elements | `r_dict(str, None)` | Sets of ASCII strings |
| `ObjectSetStrategy` | Mixed/object elements | `r_dict(W_Root, None)` | General-purpose |
| `IdentitySetStrategy` | Identity-based comparison | `r_dict(W_Root, None)` | Identity sets |

**Sources:** [pypy/objspace/std/setobject.py:712-803](), [pypy/objspace/std/setobject.py:805-898](), [pypy/objspace/std/setobject.py:900-1039]()

### Set Strategy Switching

Similar to dictionaries, set strategies switch to `ObjectSetStrategy` when encountering incompatible element types:

```mermaid
graph TB
    EmptySet["EmptySetStrategy"]
    Integer["IntegerSetStrategy"]
    Bytes["BytesSetStrategy"]
    Ascii["AsciiSetStrategy"]
    Identity["IdentitySetStrategy"]
    ObjectSet["ObjectSetStrategy"]
    
    EmptySet -->|"add W_IntObject"| Integer
    EmptySet -->|"add W_BytesObject"| Bytes
    EmptySet -->|"add ASCII W_UnicodeObject"| Ascii
    EmptySet -->|"add identity type"| Identity
    EmptySet -->|"add other type"| ObjectSet
    
    Integer -->|"add non-int"| ObjectSet
    Bytes -->|"add non-bytes"| ObjectSet
    Ascii -->|"add non-ASCII"| ObjectSet
    Identity -->|"add wrong type"| ObjectSet
```

**Sources:** [pypy/objspace/std/setobject.py:827-840]()

### AbstractUnwrappedSetStrategy

Specialized set strategies inherit from `AbstractUnwrappedSetStrategy`, which provides common functionality for strategies that store unwrapped (non-boxed) elements:

- `is_correct_type()`: Check if an element matches the strategy's type
- `unwrap()`: Convert wrapped element to unwrapped representation
- `wrap()`: Convert unwrapped element to wrapped representation
- `get_storage_from_list()`: Initialize storage from a list of elements

This mixin handles storage creation, copying, and element conversion, leaving only type-specific logic to concrete strategies.

**Sources:** [pypy/objspace/std/setobject.py:900-1039]()

## Storage and Iteration

### Dictionary Storage

Dictionary strategies use `rerased` pairs to type-erase storage while maintaining type safety:

```python
erase, unerase = rerased.new_erasing_pair("bytes")
```

Each strategy has its own `erase`/`unerase` pair. Storage is accessed via `strategy.unerase(w_dict.dstorage)` which returns the typed dictionary.

**Sources:** [pypy/objspace/std/dictmultiobject.py:1-7]()

### Set Storage

Set strategies also use erased storage. Since sets don't need values, they store `r_dict(key_type, None)` where the value is always `None`:

```python
setdata = self.get_empty_dict()
for w_item in list_w:
    setdata[self.unwrap(w_item)] = None
return self.erase(setdata)
```

**Sources:** [pypy/objspace/std/setobject.py:917-921]()

### Iterator Implementation

Both dictionaries and sets provide iterator implementations for keys, values, and items. Iterators are created using factory functions:

```mermaid
graph LR
    Dict["W_DictMultiObject"]
    Strategy["DictStrategy"]
    Iterator["DictMultiIterKeysObject"]
    
    Dict -->|"descr_iterkeys()"| Strategy
    Strategy -->|"iterkeys()"| ImplIterator["IteratorImplementation"]
    ImplIterator -->|"wrapped in"| Iterator
    
    Iterator -->|"next_key()"| ImplIterator
    ImplIterator -->|"returns"| Key["w_key or None"]
```

The `create_iterator_classes()` function generates iterator wrapper classes for each strategy type, creating `W_DictMultiIterKeysObject`, `W_DictMultiIterValuesObject`, and `W_DictMultiIterItemsObject`.

**Sources:** [pypy/objspace/std/dictmultiobject.py:847-976]()

### Optimized List Views

Strategies provide `listview_bytes()`, `listview_ascii()`, and `listview_int()` methods that return unwrapped lists when the strategy stores homogeneous data. This enables efficient operations on dictionary keys and set elements without wrapping/unwrapping overhead.

**Sources:** [pypy/objspace/std/dictmultiobject.py:598-605](), [pypy/objspace/std/setobject.py:85-95]()

## Special Dictionary Strategies

### KwargsDictStrategy

`KwargsDictStrategy` optimizes dictionaries created from `**kwargs` in function calls. It stores keys and values in parallel lists rather than a hash table, which is faster for small dictionaries with known string keys:

```python
storage = (["key1", "key2", "key3"], [value1, value2, value3])
```

Linear search is acceptable because kwargs dictionaries are typically small. When the dictionary grows beyond 16 entries, it switches to `BytesDictStrategy`.

**Sources:** [pypy/objspace/std/kwargsdict.py:29-166]()

### EmptyKwargsDictStrategy

A variant of `EmptyDictStrategy` that switches to `KwargsDictStrategy` instead of `BytesDictStrategy` when the first string key is inserted. This ensures kwargs dictionaries start with the optimized representation.

**Sources:** [pypy/objspace/std/kwargsdict.py:17-27]()

## Summary Table: Strategy Characteristics

| Feature | Dict Strategies | Set Strategies |
|---------|----------------|----------------|
| Base class | `DictStrategy` | `SetStrategy` |
| Storage | `r_dict(key, value)` | `r_dict(element, None)` |
| Empty strategy | `EmptyDictStrategy` | `EmptySetStrategy` |
| String-optimized | `BytesDictStrategy`, `UnicodeDictStrategy` | `BytesSetStrategy`, `AsciiSetStrategy` |
| Integer-optimized | `IntDictStrategy` | `IntegerSetStrategy` |
| Fallback | `ObjectDictStrategy` | `ObjectSetStrategy` |
| Special strategies | `MapDictStrategy`, `ModuleDictStrategy`, `KwargsDictStrategy` | `IdentitySetStrategy` |
| Switching trigger | Incompatible key type | Incompatible element type |
| Memory optimization | Shared maps (MapDict), cells (ModuleDict) | N/A |

**Sources:** [pypy/objspace/std/dictmultiobject.py:506-721](), [pypy/objspace/std/setobject.py:712-1539]()

---

