<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/monty · extra page Built-in Types · fetched 2026-11-25 -->

# Built-in Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/monty/src/heap/mod.rs](crates/monty/src/heap/mod.rs)
- [crates/monty/src/modules/collections/mod.rs](crates/monty/src/modules/collections/mod.rs)
- [crates/monty/src/modules/dataclasses/mod.rs](crates/monty/src/modules/dataclasses/mod.rs)
- [crates/monty/src/types/bytes.rs](crates/monty/src/types/bytes.rs)
- [crates/monty/src/types/class.rs](crates/monty/src/types/class.rs)
- [crates/monty/src/types/deque.rs](crates/monty/src/types/deque.rs)
- [crates/monty/src/types/dict.rs](crates/monty/src/types/dict.rs)
- [crates/monty/src/types/dict_view.rs](crates/monty/src/types/dict_view.rs)
- [crates/monty/src/types/generic_alias.rs](crates/monty/src/types/generic_alias.rs)
- [crates/monty/src/types/host_class.rs](crates/monty/src/types/host_class.rs)
- [crates/monty/src/types/instance.rs](crates/monty/src/types/instance.rs)
- [crates/monty/src/types/list.rs](crates/monty/src/types/list.rs)
- [crates/monty/src/types/namedtuple.rs](crates/monty/src/types/namedtuple.rs)
- [crates/monty/src/types/partial.rs](crates/monty/src/types/partial.rs)
- [crates/monty/src/types/path.rs](crates/monty/src/types/path.rs)
- [crates/monty/src/types/range.rs](crates/monty/src/types/range.rs)
- [crates/monty/src/types/set.rs](crates/monty/src/types/set.rs)
- [crates/monty/src/types/slice.rs](crates/monty/src/types/slice.rs)
- [crates/monty/src/types/str.rs](crates/monty/src/types/str.rs)
- [crates/monty/src/types/tuple.rs](crates/monty/src/types/tuple.rs)
- [crates/monty/src/types/union.rs](crates/monty/src/types/union.rs)
- [docs/limitations/classes.md](docs/limitations/classes.md)
- [docs/limitations/dataclasses.md](docs/limitations/dataclasses.md)

</details>



This page documents Monty's runtime implementations of Python's built-in types including containers (`List`, `Dict`, `Tuple`, `Set`), sequences (`Str`, `Bytes`), numeric types (`Int`, `Float`, `Bool`, `LongInt`), and special types (`Range`, `Slice`, `Path`, `deque`, `NamedTuple`, dict views, and classes/instances). For information about the optional type checking system, see [Type Checking](#3.4.2). For details on memory management and reference counting, see [Memory Management](#3.3.3).

---

## Value Representation

Monty employs a **hybrid value representation** to optimize performance and memory usage. The main enum `Value` distinguishes between **immediate values** stored inline and **heap-allocated values** accessed via `Ref(HeapId)`.

```mermaid
graph TB
    Value["Value enum (crates/monty/src/value.rs)"]

    subgraph Immediate["Immediate Values (no heap allocation)"]
        Int["Int(i64)"]
        Float["Float(f64)"]
        Bool["Bool(bool)"]
        None["None singleton"]
        InternString["InternString(StringId)"]
        InternBytes["InternBytes(BytesId)"]
    end

    subgraph HeapRef["Heap References (heap allocation required)"]
        Ref["Ref(HeapId) -> HeapData"]
    end

    Value --> Immediate
    Value --> HeapRef

    Ref --> HeapData["HeapData enum (crates/monty/src/heap.rs)"]

    subgraph HeapTypes["Heap-Allocated Types"]
        Str["Str (Box<str>)"]
        Bytes["Bytes (Vec<u8>)"]
        List["List (Vec<Value>)"]
        Tuple["Tuple (SmallVec<[Value; 2]>)"]
        Dict["Dict (HashTable + Vec)"]
        Set["Set (HashTable + Vec)"]
        Range["Range (start,stop,step)"]
        Deque["Deque (VecDeque<Value>)"]
        Path["Path (String)"]
    end

    HeapData --> Str
    HeapData --> Bytes
    HeapData --> List
    HeapData --> Tuple
    HeapData --> Dict
    HeapData --> Set
    HeapData --> Range
    HeapData --> Deque
    HeapData --> Path
```

- **Immediate Values** include small integers, floats, booleans, singleton None, and interned string/byte references [crates/monty/src/value.rs:20-43]().
- **HeapData enum** stores all heap-allocated Python values, including varied container and special types [crates/monty/src/heap.rs:32-34]().

**Sources:** [crates/monty/src/value.rs:1-100](), [crates/monty/src/heap.rs:32-34](), [crates/monty/src/types/tuple.rs:47-49]()

---

## Container Types

### List

Python `list` is represented as a dynamically sized `Vec<Value>` with reference counting and optimized GC [crates/monty/src/types/list.rs:66-74]().

#### Internal Structure

```mermaid
graph TB
    List["List struct (crates/monty/src/types/list.rs)"]

    items["items: Vec<Value>"]
    contains_refs["contains_refs: bool"]

    List --> items
    List --> contains_refs

    items --> v1["Value::Int(42)"]
    items --> v2["Value::Ref(id1)"]

    v2 --> heap1["HeapData::Str"]
```

- The `contains_refs` boolean flags if any element is a `Value::Ref` variant [crates/monty/src/types/list.rs:70-74](). 
- This flag enables **GC optimization** by skipping heap reference traversal in `collect_child_ids` and `py_dec_ref_ids` when no refs are present [crates/monty/src/types/list.rs:116-123]().

#### Key Methods

- `append(item)` — Add an item to the end.
- `insert(index, item)` — Insert item at index, matching Python's out-of-bounds behavior [crates/monty/src/types/list.rs:39-40]().
- `init(vm, args)` — Constructor for `list(iterable)` [crates/monty/src/types/list.rs:1-30]().

**Sources:** [crates/monty/src/types/list.rs:1-173]()

---

### Dict

Python `dict` preserves insertion order using a combination of a hash table (`PyHashTable`) and a dense vector (`Vec<DictEntry>`), matching Python 3.7+ behavior [crates/monty/src/types/dict.rs:62-91]().

#### Internal Structure

- `table` uses `PyHashTable<DictEntry>` for O(1) lookups and insertion order preservation [crates/monty/src/types/dict.rs:78-91]().
- `contains_refs` flag tracks whether any key or value is a `Value::Ref` [crates/monty/src/types/dict.rs:78-85]().
- `kind` distinguishes a plain `dict` from `collections.defaultdict` or `Counter` [crates/monty/src/types/dict.rs:86-91]().

**Sources:** [crates/monty/src/types/dict.rs:1-161]()

---

### Tuple

Python `tuple` is an immutable sequence stored with an inline optimization via `SmallVec` [crates/monty/src/types/tuple.rs:10-26]().

- **Optimization:** Uses `SmallVec<[Value; 2]>` to store up to 2 elements inline, avoiding heap allocation for common cases like `enumerate()` or 2-tuples [crates/monty/src/types/tuple.rs:47-52]().
- **Interning:** `allocate_tuple` returns a singleton empty tuple for `()` to maintain identity [crates/monty/src/types/tuple.rs:156-162]().
- **Hashing:** `cached_hash` is computed on first `py_hash` call and reused [crates/monty/src/types/tuple.rs:68-82]().

**Sources:** [crates/monty/src/types/tuple.rs:1-181]()

---

### NamedTuple

Python `namedtuple` combines tuple-like index access with named attribute access [crates/monty/src/types/namedtuple.rs:12-18]().

- Stores field names (`field_names: Vec<EitherStr>`), values (`items: Vec<Value>`), and an optional `class_id` reference to a `NamedTupleClass` [crates/monty/src/types/namedtuple.rs:70-88]().
- Supports immutable tuple operations, descriptive reprs, and hashing [crates/monty/src/types/namedtuple.rs:19-24]().

**Sources:** [crates/monty/src/types/namedtuple.rs:1-190]()

---

### Set and FrozenSet

Both `Set` and `FrozenSet` use a shared `SetStorage` structure [crates/monty/src/types/set.rs:67-76]().

- Uses `PyHashTable<SetEntry>` and a dense vector of `SetEntry` to preserve insertion order [crates/monty/src/types/set.rs:29-76]().
- `add()` and `remove()` methods handle hash-based lookup and entry management [crates/monty/src/types/set.rs:130-194]().

**Sources:** [crates/monty/src/types/set.rs:1-194]()

---

## Sequence Types

### Str

Python string type wrapping a Rust `Box<str>` [crates/monty/src/types/str.rs:44-50]().

- **Caching:** Caches its Python hash and ASCII status using `Cell<Option<HashValue>>` and `Cell<Option<bool>>` [crates/monty/src/types/str.rs:44-50]().
- **Character Length:** `char_len()` handles ASCII optimization (O(1)) vs full UTF-8 counting [crates/monty/src/types/str.rs:87-93]().
- **Views:** `PyStr` provides a string view preserving Python identity (`Interned`, `Inline`, or `Heap`) [crates/monty/src/types/str.rs:146-150]().

**Sources:** [crates/monty/src/types/str.rs:1-182]()

---

### Bytes

Python `bytes` type wrapping a `Vec<u8>` [crates/monty/src/types/bytes.rs:3-7]().

- Unlike `Str`, methods like `isalpha()` or `lower()` only recognize ASCII characters (0-127) [crates/monty/src/types/bytes.rs:5-7]().
- Supports encoding/decoding, hex representations, string transformations, and search methods [crates/monty/src/types/bytes.rs:11-65]().

**Sources:** [crates/monty/src/types/bytes.rs:1-174]()

---

## Special Types

### Range

The `Range` object represents an immutable sequence of integers computed lazily [crates/monty/src/types/range.rs:1-32]().

- Stores `start`, `stop`, and `step` as `i64` [crates/monty/src/types/range.rs:34-41]().
- `contains(n)` performs O(1) alignment checks using `i128` arithmetic to avoid overflow [crates/monty/src/types/range.rs:100-111]().
- `getitem_slice` computes a new sub-range [crates/monty/src/types/range.rs:149-178]().

**Sources:** [crates/monty/src/types/range.rs:1-178]()

---

### deque

Python's `collections.deque` is a double-ended queue backed by a `VecDeque<Value>` [crates/monty/src/types/deque.rs:76-80]().

- Supports an optional `maxlen` which evicts elements from the opposite end upon overflow [crates/monty/src/types/deque.rs:76-95]().
- Maintains a structural mutation counter (`state`) mirroring CPython to track iterator invalidation [crates/monty/src/types/deque.rs:91-95]().

**Sources:** [crates/monty/src/types/deque.rs:1-185]()

---

### Slices and Dict Views

- **Slices:** Represented via `Slice` supporting start, stop, and step bounds for indexing sequences and ranges [crates/monty/src/types/slice.rs:1-1]().
- **Dict Views:** `DictKeysView`, `DictValuesView`, and `DictItemsView` provide live views into an underlying dictionary without copying contents [crates/monty/src/types/dict_view.rs:20-37]().

**Sources:** [crates/monty/src/types/dict_view.rs:1-179]()

---

### Classes and Instances

- **Classes / Instances:** Dynamic user-defined classes and instances (`Instance`, `Class`) handle attribute lookups, method dispatch, and state encapsulation [crates/monty/src/types/instance.rs:1-1](), [crates/monty/src/types/class.rs:1-1]().

**Sources:** [crates/monty/src/types/instance.rs:1-1](), [crates/monty/src/types/class.rs:1-1]()

---

## Summary Diagram: Runtime Python Types ↔ Code Entities

```mermaid
graph LR
    Value["Value (crates/monty/src/value.rs)"]
    HeapData["HeapData (crates/monty/src/heap.rs)"]
    PyTrait["PyTrait (crates/monty/src/types/mod.rs)"]

    Value -->|Immediate| Int["Int(i64)"]
    Value -->|Immediate| Bool["Bool(bool)"]
    Value --> HeapData

    HeapData --> Str["Str (crates/monty/src/types/str.rs)"]
    HeapData --> List["List (crates/monty/src/types/list.rs)"]
    HeapData --> Dict["Dict (crates/monty/src/types/dict.rs)"]
    HeapData --> Tuple["Tuple (crates/monty/src/types/tuple.rs)"]
    HeapData --> Set["SetStorage (crates/monty/src/types/set.rs)"]
    HeapData --> Range["Range (crates/monty/src/types/range.rs)"]
    HeapData --> Deque["Deque (crates/monty/src/types/deque.rs)"]

    Str --- PyTrait
    List --- PyTrait
    Dict --- PyTrait
    Tuple --- PyTrait
    Set --- PyTrait
    Range --- PyTrait
    Deque --- PyTrait
```

**Sources:** [crates/monty/src/value.rs:20-43](), [crates/monty/src/heap.rs:32-34](), [crates/monty/src/types/list.rs:66-74](), [crates/monty/src/types/dict.rs:78-91](), [crates/monty/src/types/tuple.rs:68-82]()

---

