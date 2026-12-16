<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/vmoe · page 8 Utilities and Support Systems · fetched 2026-11-24 -->

# Utilities and Support Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vmoe/checkpoints/serialization.py](vmoe/checkpoints/serialization.py)
- [vmoe/checkpoints/serialization_test.py](vmoe/checkpoints/serialization_test.py)
- [vmoe/checkpoints/types.py](vmoe/checkpoints/types.py)
- [vmoe/utils.py](vmoe/utils.py)
- [vmoe/utils_test.py](vmoe/utils_test.py)

</details>



## Purpose and Scope

This page documents utility modules and support systems that provide foundational functionality across the VMoE codebase. These include general-purpose helper functions for PRNG management, safe iteration, string parsing, and performance analysis ([vmoe/utils.py]()), as well as a custom serialization system for checkpoint-specific data types ([vmoe/checkpoints/serialization.py]()).

For checkpoint saving/loading mechanics, see [Sharded Checkpoints](#6.1). For parameter transformation during initialization, see [Parameter Mapping Rules](#6.3). For distributed computing utilities, see [Mesh and Partitioning](#5.1).

---

## General Utilities

The [vmoe/utils.py]() module provides general-purpose utility functions used throughout the codebase, organized into several categories: PRNG management, safe iteration, callable parsing, and performance analysis.

### Utility Functions Overview

```mermaid
graph TB
    subgraph "PRNG Management"
        MakeRngs["make_rngs()<br/>Create dict of PRNG keys"]
        TreeRngsSplit["tree_rngs_split()<br/>Split PyTree of keys"]
    end
    
    subgraph "Safe Iteration"
        SafeZipIter["SafeZipIterator<br/>Class ensuring equal lengths"]
        SafeZip["safe_zip()<br/>Returns SafeZipIterator"]
        SafeMap["safe_map()<br/>Map with length check"]
    end
    
    subgraph "String Processing"
        ParseCall["parse_call()<br/>String to callable conversion"]
        MatchFn["make_match_fn_from_regex_list()<br/>Create regex matcher"]
    end
    
    subgraph "Miscellaneous"
        MultiplyNoNan["multiply_no_nan()<br/>Safe multiplication"]
        PartialClass["partialclass()<br/>Subclass with partial args"]
        GetFlops["get_flops_and_seconds_per_device()<br/>Performance metrics"]
    end
    
    MakeRngs -->|"seed: int"| Dict["Dict[str, PRNGKey]"]
    TreeRngsSplit -->|"num_splits"| Tuple["Tuple of PyTrees"]
    
    SafeZipIter -->|"raises"| Error["SafeZipIteratorError<br/>if lengths differ"]
    SafeZip -->|"uses"| SafeZipIter
    SafeMap -->|"uses"| SafeZipIter
    
    ParseCall -->|"returns"| CallableTuple["(callable, args, kwargs)"]
    MatchFn -->|"returns"| MatchFnOut["Callable[[str], bool]"]
    
    GetFlops -->|"compiled_fn"| CostAnalysis["(flops, seconds)<br/>from XLA"]
```

**Utility Functions and Their Roles**

Sources: [vmoe/utils.py:1-190]()

### PRNG Management

The codebase provides utilities for managing JAX PRNG keys, which are essential for reproducible random operations in training and evaluation.

#### make_rngs

Creates a dictionary of PRNG keys from a seed value. Used during initialization to create separate random number streams for different purposes (e.g., 'params', 'dropout', 'gating').

```python
# Usage example
rngs = make_rngs(('params', 'dropout'), seed=42)
# Returns: {'params': PRNGKey(...), 'dropout': PRNGKey(...)}
```

**Implementation:** [vmoe/utils.py:43-47]()

#### tree_rngs_split

Splits a PyTree of PRNG keys into multiple PyTrees, maintaining the tree structure. This is used when multiple independent random operations need to be performed while preserving PRNG state organization.

```python
# Usage example
rngs = {'params': key1, 'dropout': key2}
rng1, rng2 = tree_rngs_split(rngs, num_splits=2)
# Each output has the same structure: {'params': ..., 'dropout': ...}
```

**Implementation:** [vmoe/utils.py:168-173]()

Sources: [vmoe/utils.py:43-47](), [vmoe/utils.py:168-173]()

### Safe Iteration Utilities

The safe iteration utilities ensure that all iterables being zipped have the same length, raising an error if they don't. This prevents silent bugs where mismatched iterator lengths could lead to data loss.

#### SafeZipIterator

A class that implements lazy zip over multiple iterators, enforcing equal lengths. When one iterator is exhausted before others, it raises `SafeZipIteratorError`.

**Key Methods:**
- `__init__(*iterators)`: Initializes with multiple iterators
- `__next__()`: Returns tuple of next elements, raises `SafeZipIteratorError` if lengths differ

**Implementation:** [vmoe/utils.py:130-156]()

#### safe_zip and safe_map

Convenience functions that use `SafeZipIterator`:

- `safe_zip(*iterables)`: Returns a `SafeZipIterator` instance
- `safe_map(f, *iterables)`: Applies function `f` to tuples from `SafeZipIterator`

**Usage Example:**
```python
# This will raise SafeZipIteratorError
try:
    list(safe_zip([1, 2], ['a']))  # Different lengths
except SafeZipIteratorError:
    print("Caught mismatched lengths")

# This works
list(safe_zip([1, 2], ['a', 'b']))  # [(1, 'a'), (2, 'b')]
```

Sources: [vmoe/utils.py:126-166](), [vmoe/utils_test.py:71-88]()

### String-to-Callable Conversion

#### parse_call

Parses a string representing a function or class call, returning the callable object along with positional and keyword arguments. This enables configuration-driven callable creation.

```mermaid
graph LR
    Input["String Input<br/>Examples"]
    ParseCall["parse_call()"]
    Output["Output Tuple"]
    
    Input -->|"'foo'"| ParseCall
    Input -->|"'foo(25)'"| ParseCall
    Input -->|"'foo.bar.baz'"| ParseCall
    Input -->|"'module.Class(x=1)'"| ParseCall
    
    ParseCall --> Output
    Output -->|"(callable, args, kwargs)"| Usage["Usage:<br/>callable(*args, **kwargs)"]
    
    ParseCall -.->|"uses"| AST["ast.parse()<br/>ast.literal_eval()"]
    ParseCall -.->|"uses"| Import["importlib.import_module()"]
```

**Parsing Rules:**
1. Simple name: `'foo'` → `(module.foo, (), {})`
2. Call with args: `'foo(25)'` → `(module.foo, (25,), {})`
3. Dotted path: `'foo.bar.baz'` → `(foo.bar.baz, (), {})`
4. Full call: `'foo(1, x=2)'` → `(module.foo, (1,), {'x': 2})`

**Restrictions:**
- No nested calls (e.g., `'foo().bar()'` not allowed)
- Arguments must be Python literals (parsed via `ast.literal_eval`)

**Implementation:** [vmoe/utils.py:59-109]()

Sources: [vmoe/utils.py:59-109](), [vmoe/utils_test.py:25-43]()

### Performance Analysis

#### get_flops_and_seconds_per_device

Extracts FLOPs and optimal execution time from a compiled JAX function's cost analysis. Returns `None` for values that are unavailable or negative (common on GPU platforms).

**Returns:** `Tuple[float | None, float | None]`
- `flops_per_device`: Floating-point operations per device
- `seconds_per_device`: Optimal execution time per device

**Implementation:** [vmoe/utils.py:27-40]()

### Miscellaneous Utilities

#### multiply_no_nan

Safely multiplies two arrays, returning 0 when `x` is 0, even if `y` is NaN or infinite. Provides safe gradients. Equivalent to `tf.math.multiply_no_nan`.

**Implementation:** [vmoe/utils.py:50-56]()

#### partialclass

Creates a subclass with partial application of constructor arguments. Similar to `functools.partial` but for classes.

```python
@dataclasses.dataclass
class Config:
    learning_rate: float
    batch_size: int

# Create subclass with pre-set learning_rate
FixedLRConfig = partialclass(Config, learning_rate=0.001)
config = FixedLRConfig(batch_size=256)
# config.learning_rate == 0.001, config.batch_size == 256
```

**Implementation:** [vmoe/utils.py:112-123]()

#### make_match_fn_from_regex_list

Creates a function that returns `True` if a string matches any regex in a list. Used for pattern matching in parameter rules and configuration.

**Implementation:** [vmoe/utils.py:176-189]()

Sources: [vmoe/utils.py:27-40](), [vmoe/utils.py:50-56](), [vmoe/utils.py:112-123](), [vmoe/utils.py:176-189]()

---

## Custom Type Serialization

The serialization system extends Flax's msgpack-based serialization to support custom checkpoint types. This enables efficient serialization of sparse array representations and checkpoint metadata.

### Architecture Overview

```mermaid
graph TB
    subgraph "High-Level API"
        ToBytes["to_bytes()<br/>PyTree → bytes"]
        FromBytes["from_bytes()<br/>bytes → PyTree"]
    end
    
    subgraph "Mid-Level API"
        MsgpackSerialize["msgpack_serialize()<br/>Chunking + encoding"]
        MsgpackRestore["msgpack_restore()<br/>Decoding + unchunking"]
    end
    
    subgraph "Low-Level Encoders"
        ExtPack["_msgpack_ext_pack()<br/>Custom type encoder"]
        ExtUnpack["_msgpack_ext_unpack()<br/>Custom type decoder"]
    end
    
    subgraph "Custom Types"
        Slice["Slice<br/>Hashable slice"]
        SliceNd["SliceNd<br/>Multi-axis slice"]
        SliceNdArray["SliceNdArray<br/>Array of SliceNd"]
        ArrayChunks["ArrayChunks<br/>Chunked arrays"]
        LazyArrayChunks["LazyArrayChunks<br/>Lazy chunking"]
        IndexInfo["IndexInfo<br/>Checkpoint metadata"]
        ShapedArray["ShapedArray<br/>JAX shape info"]
    end
    
    ToBytes -->|"uses"| ToStateDict["to_state_dict()"]
    ToStateDict --> MsgpackSerialize
    MsgpackSerialize --> ExtPack
    
    FromBytes -->|"uses"| FromStateDict["from_state_dict()"]
    MsgpackRestore --> FromStateDict
    ExtUnpack --> MsgpackRestore
    
    ExtPack -.->|"encodes"| Slice
    ExtPack -.->|"encodes"| SliceNd
    ExtPack -.->|"encodes"| SliceNdArray
    ExtPack -.->|"encodes"| ArrayChunks
    ExtPack -.->|"encodes"| LazyArrayChunks
    ExtPack -.->|"encodes"| IndexInfo
    ExtPack -.->|"encodes"| ShapedArray
    
    ExtUnpack -.->|"decodes"| Slice
    ExtUnpack -.->|"decodes"| SliceNd
    ExtUnpack -.->|"decodes"| SliceNdArray
    ExtUnpack -.->|"decodes"| ArrayChunks
    ExtUnpack -.->|"decodes"| IndexInfo
    ExtUnpack -.->|"decodes"| ShapedArray
```

**Serialization System Architecture**

Sources: [vmoe/checkpoints/serialization.py:1-314]()

### Serializable Custom Types

The serialization system supports the following custom types defined in [vmoe/checkpoints/types.py]():

| Type | Purpose | Key Properties |
|------|---------|----------------|
| `Slice` | Hashable, comparable slice object | Supports equality, hashing, ordering |
| `SliceNd` | Tuple of `Slice` for multi-axis slicing | Immutable, supports `chunk(array)` |
| `SliceNdArray` | NumPy array of `SliceNd` elements | Supports reshape, tiling |
| `ArrayChunks` | Container for chunked array data | Maps array IDs to chunks + slices |
| `LazyArrayChunks` | Lazy version avoiding data copies | Delays slicing until serialization |
| `IndexInfo` | Checkpoint metadata | Global shape, slices, shard indices |
| `ShapedArray` | JAX shape/dtype information | Used in checkpoint metadata |

#### Slice

A hashable and comparable wrapper around Python's `slice` object. Unlike built-in slices, `Slice` can be used in sets and as dictionary keys.

**Constructor Patterns:**
```python
Slice()              # slice(None)
Slice(5)             # slice(5)
Slice(2, 5)          # slice(2, 5)
Slice(2, 5, 2)       # slice(2, 5, 2)
Slice(slice(2, 5))   # From existing slice
```

**Properties:**
- `.start`, `.stop`, `.step`: Access slice components
- `.slice`: Returns underlying `slice` object
- `.tuple`: Returns `(start, stop, step)` tuple

**Implementation:** [vmoe/checkpoints/types.py:31-84]()

#### SliceNd

A tuple of `Slice` objects for slicing multi-dimensional arrays. Immutable and provides a `chunk(array)` method to apply the slices.

```python
# Create multi-axis slice
slice_nd = SliceNd(Slice(0, 10), Slice(5, 15), Slice(None))

# Apply to array
chunk = slice_nd.chunk(array)
# Equivalent to: array[0:10, 5:15, :]
```

**Implementation:** [vmoe/checkpoints/types.py:86-102]()

#### SliceNdArray

A NumPy array where each element is a `SliceNd`. Used to represent complex slicing patterns across multiple chunks.

**Creation Methods:**
```python
# From sequence
slices = [SliceNd(Slice(0, 5)), SliceNd(Slice(5, 10))]
slice_array = SliceNdArray.create(slices, shape=(2,))

# With tiling
slice_array = SliceNdArray.create(slices, tile=(2, 3))
```

**Implementation:** [vmoe/checkpoints/types.py:104-126]()

Sources: [vmoe/checkpoints/types.py:31-126]()

### Array Chunking Types

#### ArrayChunks

Stores chunks of one or more arrays, where each array is identified by an integer ID. A "chunk" is the result of slicing an array.

**Structure:**
- `chunks: Dict[int, List[Array]]` - Maps array IDs to chunks
- `global_slices: Dict[int, List[SliceNd]]` - Maps IDs to corresponding slices

**Methods:**
- `add(index, chunk, global_slice)`: Add a chunk
- `has_index(index)`: Check if array ID exists
- `iter_chunks(index)`: Iterate over `(chunk, global_slice)` pairs

**Usage Pattern:**
```python
array_chunks = ArrayChunks()
array_chunks.add(0, chunk_data, SliceNd(Slice(0, 100)))
array_chunks.add(0, chunk_data2, SliceNd(Slice(100, 200)))

for chunk, global_slice in array_chunks.iter_chunks(0):
    # Process each chunk
    pass
```

**Implementation:** [vmoe/checkpoints/types.py:133-163]()

#### LazyArrayChunks

A lazy version of `ArrayChunks` that avoids creating chunk copies during construction. Instead, it stores references to the original array along with local and global slices, performing the actual slicing during iteration or serialization.

**Structure:**
- `chunks: Dict[int, List[Tuple[Array, SliceNd, SliceNd]]]`
  - Each tuple: `(array, local_slice, global_slice)`

**Benefit:** Reduces memory overhead by not duplicating data until necessary.

**Implementation:** [vmoe/checkpoints/types.py:165-179]()

Sources: [vmoe/checkpoints/types.py:133-179]()

### IndexInfo

Metadata structure for checkpointed arrays, storing information about how array chunks are distributed across shard files.

**Attributes:**
- `global_shape: core.ShapedArray` - Global array shape and dtype
- `global_slices: Sequence[SliceNd]` - Global slice for each chunk
- `shards: Sequence[int]` - Shard file index for each chunk

**Usage:** Written to checkpoint index files to enable reconstruction of distributed arrays.

**Implementation:** [vmoe/checkpoints/types.py:181-195]()

Sources: [vmoe/checkpoints/types.py:181-195]()

### Msgpack Extensions

The serialization system registers custom msgpack extension types to handle the checkpoint types. Each type has a unique code and corresponding encoder/decoder functions.

#### Extension Type Codes

```python
class _MsgpackExtType(enum.IntEnum):
    ndarray = 1
    native_complex = 2
    npscalar = 3
    shaped_array = 4
    slice = 5
    slice_nd = 6
    slice_nd_array = 7
    index_info = 8
```

**Implementation:** [vmoe/checkpoints/serialization.py:149-159]()

#### Encoding Process

```mermaid
graph TD
    Input["Python Object"]
    CheckType{"Check Type"}
    
    Input --> CheckType
    
    CheckType -->|"ShapedArray"| EncodeShapedArray["_shaped_array_to_bytes()<br/>Encode shape, dtype, weak_type"]
    CheckType -->|"Slice"| EncodeSlice["_slice_to_bytes()<br/>Encode start, stop, step"]
    CheckType -->|"SliceNd"| EncodeSliceNd["_slice_nd_to_bytes()<br/>Encode tuple of Slices"]
    CheckType -->|"SliceNdArray"| EncodeSliceNdArray["_slice_nd_array_to_bytes()<br/>Encode shape + flattened SliceNds"]
    CheckType -->|"LazyArrayChunks"| EncodeLazyChunks["_lazy_array_chunks_encode()<br/>Process chunks + subchunking"]
    CheckType -->|"IndexInfo"| EncodeIndexInfo["_index_info_to_bytes()<br/>Encode shape, slices, shards"]
    CheckType -->|"ndarray/Array"| EncodeArray["_ndarray_to_bytes()<br/>Flax serialization"]
    
    EncodeShapedArray --> ExtType["msgpack.ExtType(code, data)"]
    EncodeSlice --> ExtType
    EncodeSliceNd --> ExtType
    EncodeSliceNdArray --> ExtType
    EncodeLazyChunks --> SpecialDict["Dict with magic key"]
    EncodeIndexInfo --> ExtType
    EncodeArray --> ExtType
    
    ExtType --> Msgpack["msgpack.packb()"]
    SpecialDict --> Msgpack
```

**Encoder Function: _msgpack_ext_pack**

The main encoder function checks the object type and delegates to type-specific encoders:

**Implementation:** [vmoe/checkpoints/serialization.py:266-290]()

#### Decoding Process

The decoding process mirrors encoding, using `_msgpack_ext_unpack` to reconstruct objects from their byte representations.

**Decoder Function: _msgpack_ext_unpack**

**Implementation:** [vmoe/checkpoints/serialization.py:293-313]()

Sources: [vmoe/checkpoints/serialization.py:149-313]()

### API Functions

#### High-Level API

| Function | Purpose | Returns |
|----------|---------|---------|
| `to_bytes(target)` | Serialize object to msgpack bytes | `bytes` |
| `from_bytes(target, encoded_bytes)` | Deserialize from msgpack bytes | Restored object |

These use Flax's `to_state_dict` / `from_state_dict` for state-dict registration support.

**Implementations:** [vmoe/checkpoints/serialization.py:118-129](), [vmoe/checkpoints/serialization.py:58-72]()

#### Low-Level API

| Function | Purpose | Notes |
|----------|---------|-------|
| `msgpack_serialize(pytree)` | Serialize PyTree to msgpack | Chunks large arrays |
| `msgpack_restore(encoded_pytree)` | Deserialize PyTree from msgpack | Reconstructs chunked arrays |

**Features:**
- **Array Chunking:** Arrays larger than `MAX_CHUNK_SIZE` are split into multiple chunks to work around msgpack size limits
- **In-Place Modification:** `msgpack_serialize` can modify the input PyTree in-place for efficiency
- **Custom Type Handling:** Uses `_msgpack_ext_pack` and `_msgpack_ext_unpack` hooks

**Implementations:** [vmoe/checkpoints/serialization.py:96-115](), [vmoe/checkpoints/serialization.py:75-93]()

Sources: [vmoe/checkpoints/serialization.py:58-129]()

### Usage in Checkpointing System

The custom serialization system integrates with the checkpoint system to enable efficient storage of distributed arrays:

```mermaid
graph LR
    TrainState["TrainState<br/>(params, opt_state)"]
    SaveCkpt["save_checkpoint()"]
    
    TrainState --> SaveCkpt
    
    SaveCkpt --> Chunking["Array Chunking<br/>Create LazyArrayChunks"]
    Chunking --> Index["Index File<br/>Contains IndexInfo"]
    Chunking --> Shards["Shard Files<br/>Contains array chunks"]
    
    Index -.->|"uses"| Serialize["msgpack_serialize()<br/>with custom types"]
    Shards -.->|"uses"| Serialize
    
    Serialize --> Disk["Disk Storage"]
    
    Disk --> Deserialize["msgpack_restore()<br/>with custom types"]
    Deserialize --> Reconstruct["Reconstruct Arrays<br/>from chunks"]
    Reconstruct --> LoadedState["Restored TrainState"]
```

**Integration Points:**

1. **LazyArrayChunks Encoding:** During checkpoint saving, large arrays are chunked and represented as `LazyArrayChunks`, which are then serialized using the custom encoder [vmoe/checkpoints/serialization.py:209-227]()

2. **IndexInfo Storage:** Checkpoint index files contain `IndexInfo` objects that describe array shapes, chunk locations, and shard assignments [vmoe/checkpoints/serialization.py:251-263]()

3. **SliceNd Usage:** Array chunks are identified by their global slices (`SliceNd`), enabling precise reconstruction [vmoe/checkpoints/serialization.py:185-192]()

Sources: [vmoe/checkpoints/serialization.py:209-263]()

### Testing

The serialization system includes comprehensive tests verifying round-trip serialization for all custom types:

**Test Coverage:**
- All custom types (Slice, SliceNd, SliceNdArray, ArrayChunks, LazyArrayChunks, IndexInfo, ShapedArray)
- Complex nested structures
- Large arrays requiring chunking
- NumPy scalars and complex numbers

**Test Implementation:** [vmoe/checkpoints/serialization_test.py:31-70]()

Sources: [vmoe/checkpoints/serialization_test.py:31-70]()

---

## Summary

The utilities and support systems provide essential infrastructure for the VMoE codebase:

**General Utilities ([vmoe/utils.py]()):**
- **PRNG Management:** `make_rngs`, `tree_rngs_split` for reproducible randomness
- **Safe Iteration:** `SafeZipIterator`, `safe_zip`, `safe_map` for error detection
- **String Parsing:** `parse_call` for configuration-driven object creation
- **Performance Analysis:** `get_flops_and_seconds_per_device` for profiling

**Custom Type Serialization ([vmoe/checkpoints/serialization.py]()):**
- **Custom Types:** Slice, SliceNd, SliceNdArray, ArrayChunks, LazyArrayChunks, IndexInfo
- **Msgpack Extensions:** Type-specific encoders/decoders for efficient serialization
- **Checkpoint Integration:** Enables sparse representation of distributed arrays

These systems are used throughout the codebase, particularly in checkpoint management ([Sharded Checkpoints](#6.1)), distributed computing ([Mesh and Partitioning](#5.1)), and training orchestration ([Training Loop and Orchestration](#4.1)).

---

