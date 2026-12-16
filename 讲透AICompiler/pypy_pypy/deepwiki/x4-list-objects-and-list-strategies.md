<!-- source: DeepWiki mcp.deepwiki.com · repo pypy/pypy · extra page List Objects and List Strategies · fetched 2026-11-17 -->

# List Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pypy/interpreter/baseobjspace.py](pypy/interpreter/baseobjspace.py)
- [pypy/interpreter/error.py](pypy/interpreter/error.py)
- [pypy/interpreter/executioncontext.py](pypy/interpreter/executioncontext.py)
- [pypy/interpreter/function.py](pypy/interpreter/function.py)
- [pypy/interpreter/gateway.py](pypy/interpreter/gateway.py)
- [pypy/interpreter/pycode.py](pypy/interpreter/pycode.py)
- [pypy/interpreter/pyframe.py](pypy/interpreter/pyframe.py)
- [pypy/interpreter/pyopcode.py](pypy/interpreter/pyopcode.py)
- [pypy/interpreter/test/apptest_function.py](pypy/interpreter/test/apptest_function.py)
- [pypy/interpreter/test/test_error.py](pypy/interpreter/test/test_error.py)
- [pypy/interpreter/test/test_executioncontext.py](pypy/interpreter/test/test_executioncontext.py)
- [pypy/interpreter/test/test_function.py](pypy/interpreter/test/test_function.py)
- [pypy/interpreter/test/test_gateway.py](pypy/interpreter/test/test_gateway.py)
- [pypy/interpreter/test/test_interpreter.py](pypy/interpreter/test/test_interpreter.py)
- [pypy/objspace/descroperation.py](pypy/objspace/descroperation.py)
- [pypy/objspace/std/benchmark/bench_dict.py](pypy/objspace/std/benchmark/bench_dict.py)
- [pypy/objspace/std/listobject.py](pypy/objspace/std/listobject.py)
- [pypy/objspace/std/objectobject.py](pypy/objspace/std/objectobject.py)
- [pypy/objspace/std/objspace.py](pypy/objspace/std/objspace.py)
- [pypy/objspace/std/test/apptest_userobject.py](pypy/objspace/std/test/apptest_userobject.py)
- [pypy/objspace/std/test/test_listobject.py](pypy/objspace/std/test/test_listobject.py)
- [pypy/objspace/std/test/test_liststrategies.py](pypy/objspace/std/test/test_liststrategies.py)
- [pypy/objspace/std/test/test_userobject.py](pypy/objspace/std/test/test_userobject.py)
- [pypy/objspace/std/transparent.py](pypy/objspace/std/transparent.py)
- [pypy/objspace/std/util.py](pypy/objspace/std/util.py)
- [pypy/objspace/test/apptest_descriptor.py](pypy/objspace/test/apptest_descriptor.py)
- [pypy/objspace/test/test_descroperation.py](pypy/objspace/test/test_descroperation.py)

</details>



## Purpose and Scope

This document describes PyPy's implementation of Python list objects (`list` type), focusing on the **W_ListObject** class and the **strategy pattern** used to optimize list storage. List objects dynamically switch between specialized storage strategies based on content type, enabling efficient memory usage and performance for homogeneous lists while maintaining full Python semantics.

For dictionary and set implementations using similar strategy patterns, see [Dictionary and Set Objects](#2.3.2). For the broader object space architecture, see [Object Space and Type System](#2.1).

## Core Architecture

PyPy's list implementation consists of two main components: the **W_ListObject** wrapper and multiple **ListStrategy** implementations that handle the actual storage.

```mermaid
graph TB
    subgraph "Application Level"
        PythonCode["Python Code<br/>x = [1, 2, 3]"]
    end
    
    subgraph "W_ListObject (listobject.py:291-901)"
        W_ListObject["W_ListObject<br/>Wrapper & Public API"]
        lstorage["lstorage<br/>(erased storage)"]
        strategy_ref["strategy<br/>(current strategy)"]
    end
    
    subgraph "ListStrategy Base (listobject.py:939-1108)"
        ListStrategy["ListStrategy<br/>Abstract Base"]
        erase_unerase["erase/unerase<br/>Type erasure functions"]
    end
    
    subgraph "Strategy Implementations"
        EmptyListStrategy["EmptyListStrategy<br/>listobject.py:1110-1276"]
        IntegerListStrategy["IntegerListStrategy<br/>Unwrapped int storage"]
        FloatListStrategy["FloatListStrategy<br/>Unwrapped float storage"]
        BytesListStrategy["BytesListStrategy<br/>Unwrapped bytes storage"]
        AsciiListStrategy["AsciiListStrategy<br/>Unwrapped ASCII unicode"]
        ObjectListStrategy["ObjectListStrategy<br/>Wrapped W_Root objects"]
        RangeListStrategy["RangeListStrategy<br/>(start, step, length)"]
        SimpleRangeListStrategy["SimpleRangeListStrategy<br/>(length only)"]
        IntOrFloatListStrategy["IntOrFloatListStrategy<br/>Packed int32/float"]
        SizeListStrategy["SizeListStrategy<br/>Pre-sized empty"]
    end
    
    PythonCode --> W_ListObject
    W_ListObject --> lstorage
    W_ListObject --> strategy_ref
    strategy_ref --> ListStrategy
    
    ListStrategy --> EmptyListStrategy
    ListStrategy --> IntegerListStrategy
    ListStrategy --> FloatListStrategy
    ListStrategy --> BytesListStrategy
    ListStrategy --> AsciiListStrategy
    ListStrategy --> ObjectListStrategy
    ListStrategy --> RangeListStrategy
    ListStrategy --> SimpleRangeListStrategy
    ListStrategy --> IntOrFloatListStrategy
    ListStrategy --> SizeListStrategy
    
    ListStrategy --> erase_unerase
```

**Sources:** [pypy/objspace/std/listobject.py:1-901]()

### W_ListObject

The `W_ListObject` class (lines 291-901) serves as the public interface for list objects. It delegates all operations to the current strategy:

- **lstorage**: Type-erased storage managed by the current strategy
- **strategy**: Reference to the active `ListStrategy` instance
- **space**: Reference to the object space for wrapped operations

Key characteristics:
- Inherits from `W_Root` (the base for all wrapped objects)
- Created via `__init__()` or factory methods (`from_storage_and_strategy()`, `newlist_int()`, etc.)
- Operations like `append()`, `getitem()`, `setitem()` delegate to strategy methods
- Automatically switches strategies when type requirements change

**Sources:** [pypy/objspace/std/listobject.py:291-346]()

### Storage Erasure

Each strategy uses RPython's `rerased` module to create type-erased storage pairs:

```python
erase, unerase = rerased.new_erasing_pair("strategy_name")
```

This allows storing different types (e.g., `list[int]`, `list[W_Root]`, `tuple[int, int, int]`) in the same `lstorage` field while maintaining type safety at the RPython level.

**Sources:** [pypy/objspace/std/listobject.py:1128-1130]()

## Strategy Types

PyPy provides ten specialized list strategies, each optimized for specific usage patterns:

| Strategy | Storage Type | Use Case | Example |
|----------|--------------|----------|---------|
| `EmptyListStrategy` | `None` | Empty lists | `[]` |
| `IntegerListStrategy` | `list[int]` | Homogeneous integers | `[1, 2, 3]` |
| `FloatListStrategy` | `list[float]` | Homogeneous floats | `[1.1, 2.2, 3.3]` |
| `BytesListStrategy` | `list[str]` | Homogeneous byte strings | `[b'a', b'b']` |
| `AsciiListStrategy` | `list[str]` | Homogeneous ASCII unicode | `[u'a', u'b']` |
| `ObjectListStrategy` | `list[W_Root]` | Mixed types | `[1, 'a', None]` |
| `RangeListStrategy` | `(start, step, length)` | Arithmetic progressions | `range(1, 10, 2)` |
| `SimpleRangeListStrategy` | `(length,)` | Simple ranges (0,1,n) | `range(5)` |
| `IntOrFloatListStrategy` | `list[r_longlong]` | Mixed int32/float | `[1, 2.5, 3]` |
| `SizeListStrategy` | `sizehint` | Pre-allocated empty | `list.__new__(list)` |

**Sources:** [pypy/objspace/std/listobject.py:1-1300](), [pypy/objspace/std/test/test_liststrategies.py:1-100]()

### EmptyListStrategy

The `EmptyListStrategy` (lines 1110-1276) handles empty lists with no storage allocation:

- Storage: `None` (erased)
- Operations: Most operations are no-ops or trivial
- Switching: Automatically upgrades to appropriate strategy on first append

Key methods:
- `append()`: Calls `switch_to_correct_strategy()` to select the right strategy
- `length()`: Returns 0
- `getitem()`: Raises `IndexError`

**Sources:** [pypy/objspace/std/listobject.py:1110-1276]()

### Type-Specialized Strategies

Strategies like `IntegerListStrategy`, `FloatListStrategy`, `BytesListStrategy`, and `AsciiListStrategy` store unwrapped values for performance:

```mermaid
graph LR
    IntList["IntegerListStrategy<br/>lstorage = erase([1, 2, 3])"]
    UnwrappedInts["list[int]<br/>[1, 2, 3]<br/>(RPython level)"]
    WrappedInts["[W_IntObject(1),<br/>W_IntObject(2),<br/>W_IntObject(3)]<br/>(returned to Python)"]
    
    IntList --> UnwrappedInts
    UnwrappedInts -->|"getitems()"| WrappedInts
```

Advantages:
- Reduced memory usage (no wrapper objects in storage)
- Better cache locality
- Faster JIT compilation (no boxing/unboxing in traces)

**Sources:** [pypy/objspace/std/listobject.py:1278-2100]() (approximate range for type strategies)

### RangeListStrategy and SimpleRangeListStrategy

These strategies optimize range-like lists by storing only the arithmetic progression parameters:

- **RangeListStrategy**: Stores `(start, step, length)` for `range(start, stop, step)`
- **SimpleRangeListStrategy**: Stores only `(length,)` for `range(n)` (start=0, step=1)

Operations like `getitem(i)` compute values on-the-fly: `start + i * step`. The strategy degrades to `IntegerListStrategy` when modified (e.g., `pop()` from middle).

**Sources:** [pypy/objspace/std/listobject.py:47-57](), [pypy/objspace/std/test/test_liststrategies.py:388-482]()

### IntOrFloatListStrategy

The `IntOrFloatListStrategy` handles lists containing both integers and floats by packing both types into `r_longlong` values:

- Integers (within int32 range) and floats (non-special NaN) packed together
- Uses `longlong2float` module for encoding/decoding
- Falls back to `ObjectListStrategy` for:
  - Integers outside int32 range (on 64-bit)
  - Special NaN values (specific bit patterns)
  - Non-numeric types

**Sources:** [pypy/objspace/std/listobject.py:140-149](), [pypy/objspace/std/test/test_liststrategies.py:746-1045]()

## Strategy Selection and Switching

### Initial Strategy Selection

The `get_strategy_from_list_object()` function (lines 72-98) analyzes list contents to select the optimal initial strategy:

```mermaid
flowchart TD
    Start["get_strategy_from_list_object(space, list_w, sizehint)"]
    CheckEmpty{"list_w empty?"}
    CheckSizehint{"sizehint != -1?"}
    CheckFirst["w_firstobj = list_w[0]<br/>type(w_firstobj)?"]
    CheckHomogeneous["Check remaining elements<br/>all same type?"]
    
    Start --> CheckEmpty
    CheckEmpty -->|"Yes"| CheckSizehint
    CheckSizehint -->|"Yes"| SizeStrat["SizeListStrategy"]
    CheckSizehint -->|"No"| EmptyStrat["EmptyListStrategy"]
    
    CheckEmpty -->|"No"| CheckFirst
    CheckFirst -->|"W_IntObject"| CheckInt["_get_strategy_from_list_object_int()"]
    CheckFirst -->|"W_FloatObject"| CheckFloat["_get_strategy_from_list_object_float()"]
    CheckFirst -->|"W_BytesObject"| CheckBytes["_get_strategy_from_list_object_bytes()"]
    CheckFirst -->|"W_UnicodeObject<br/>(is_ascii)"| CheckUnicode["_get_strategy_from_list_object_unicode()"]
    CheckFirst -->|"Other"| ObjectStrat["ObjectListStrategy"]
    
    CheckInt --> CheckIntHomog{"All W_IntObject?"}
    CheckIntHomog -->|"Yes"| IntStrat["IntegerListStrategy"]
    CheckIntHomog -->|"Some W_FloatObject"| IntOrFloatCheck["_get_strategy_from_list_object_int_or_float()"]
    CheckIntHomog -->|"Other"| ObjectStrat
    
    CheckFloat --> CheckFloatHomog{"All W_FloatObject?"}
    CheckFloatHomog -->|"Yes"| FloatStrat["FloatListStrategy"]
    CheckFloatHomog -->|"Some W_IntObject"| IntOrFloatCheck
    CheckFloatHomog -->|"Other"| ObjectStrat
    
    CheckBytes --> CheckBytesHomog{"All W_BytesObject?"}
    CheckBytesHomog -->|"Yes"| BytesStrat["BytesListStrategy"]
    CheckBytesHomog -->|"No"| ObjectStrat
    
    CheckUnicode --> CheckUnicodeHomog{"All W_UnicodeObject<br/>(ASCII)?"}
    CheckUnicodeHomog -->|"Yes"| AsciiStrat["AsciiListStrategy"]
    CheckUnicodeHomog -->|"No"| ObjectStrat
    
    IntOrFloatCheck --> CheckIntOrFloat{"All int32/encodable?"}
    CheckIntOrFloat -->|"Yes"| IntOrFloatStrat["IntOrFloatListStrategy"]
    CheckIntOrFloat -->|"No"| ObjectStrat
```

**Sources:** [pypy/objspace/std/listobject.py:72-149]()

The selection process uses JIT-friendly heuristics:
- Unrolls small lists (≤5 elements) with `jit.look_inside_iff()` and `jit.loop_unrolling_heuristic()`
- Checks type consistency incrementally
- Short-circuits on first incompatible type

**Sources:** [pypy/objspace/std/listobject.py:99-149]()

### Strategy Switching

Lists switch strategies when operations introduce incompatible types. The general pattern is:

```mermaid
stateDiagram-v2
    [*] --> EmptyListStrategy
    EmptyListStrategy --> IntegerListStrategy: append(W_IntObject)
    EmptyListStrategy --> FloatListStrategy: append(W_FloatObject)
    EmptyListStrategy --> BytesListStrategy: append(W_BytesObject)
    EmptyListStrategy --> AsciiListStrategy: append(W_UnicodeObject)
    EmptyListStrategy --> ObjectListStrategy: append(other)
    
    IntegerListStrategy --> IntOrFloatListStrategy: append(W_FloatObject)
    IntegerListStrategy --> ObjectListStrategy: append(other)
    
    FloatListStrategy --> IntOrFloatListStrategy: append(W_IntObject)
    FloatListStrategy --> ObjectListStrategy: append(other)
    
    IntOrFloatListStrategy --> ObjectListStrategy: append(other)
    
    BytesListStrategy --> ObjectListStrategy: append(non-bytes)
    AsciiListStrategy --> ObjectListStrategy: append(non-ascii)
    
    RangeListStrategy --> IntegerListStrategy: pop(middle)
    RangeListStrategy --> ObjectListStrategy: append(non-int)
    SimpleRangeListStrategy --> IntegerListStrategy: pop(middle)
    
    ObjectListStrategy --> ObjectListStrategy: any operation
```

**Sources:** [pypy/objspace/std/listobject.py:1172-1190](), [pypy/objspace/std/test/test_liststrategies.py:28-163]()

Strategy upgrades involve:
1. Retrieving all items via `getitems()` (wrapped form)
2. Creating new strategy instance
3. Initializing new storage via `init_from_list_w()`
4. Updating `w_list.strategy` and `w_list.lstorage`

The `switch_to_object_strategy()` method (lines 352-358) is the most common upgrade path.

**Sources:** [pypy/objspace/std/listobject.py:352-358]()

## Operation Delegation

`W_ListObject` delegates all operations to the current strategy through a consistent interface:

### Core Operations

| Operation | W_ListObject Method | ListStrategy Method | Description |
|-----------|---------------------|---------------------|-------------|
| Access | `getitem(index)` | `getitem(w_list, index)` | Get element at index |
| Modify | `setitem(index, w_item)` | `setitem(w_list, index, w_item)` | Set element at index |
| Append | `append(w_item)` | `append(w_list, w_item)` | Add element to end |
| Insert | `insert(index, w_item)` | `insert(w_list, index, w_item)` | Insert element at index |
| Pop | `pop(index)` | `pop(w_list, index)` | Remove and return element |
| Length | `length()` | `length(w_list)` | Get list length |
| Slice | `getslice(start, stop, step, length)` | `getslice(...)` | Get slice of list |
| Extend | `extend(w_iterable)` | `extend(w_list, w_iterable)` | Extend list from iterable |

**Sources:** [pypy/objspace/std/listobject.py:414-534]()

### Specialized Fast Paths

Several operations have optimized code paths for specific strategies:

1. **Fast iteration**: `getitems_fixedsize()` and `getitems_unroll()` return fixed-size lists for JIT unrolling
2. **Bulk access**: `getitems_int()`, `getitems_float()`, `getitems_bytes()`, `getitems_ascii()` return unwrapped lists when possible
3. **Fast comparison**: `list_eq()` uses JIT drivers and unrolls small lists
4. **Fast find/count**: Uses type-specialized comparisons for homogeneous strategies

**Sources:** [pypy/objspace/std/listobject.py:443-480](), [pypy/objspace/std/listobject.py:242-289](), [pypy/objspace/std/listobject.py:926-977]()

### JIT Integration

List operations integrate with PyPy's JIT through multiple mechanisms:

#### JIT Drivers

Three main JIT drivers specialize list operations:

1. **_do_extend_jitdriver** (lines 158-162): Optimizes `extend()` from iterables
   - Greens: `strategy_type`, `greenkey` (iterator type)
   - Reds: iteration state
   
2. **listrepr_jitdriver** (lines 186-190): Optimizes `repr()` generation
   - Greens: `strategy_type`, `typ` (element type)
   - Specializes on both list strategy and element type
   
3. **listeq_jitdriver** (lines 236-240): Optimizes equality comparison
   - Greens: `strategy_type1`, `strategy_type2`, `typ`
   - Specializes on both strategies and element types

**Sources:** [pypy/objspace/std/listobject.py:158-162](), [pypy/objspace/std/listobject.py:186-190](), [pypy/objspace/std/listobject.py:236-240]()

#### Unrolling Heuristics

Small lists benefit from loop unrolling:

```python
@jit.look_inside_iff(lambda w_list1, space, w_list2:
        jit.loop_unrolling_heuristic(w_list1.getitems(), 
                                     w_list1.length(), 
                                     UNROLL_CUTOFF))
```

The `UNROLL_CUTOFF` (line 44) is set to 5, meaning lists with ≤5 elements get fully unrolled in JIT traces.

**Sources:** [pypy/objspace/std/listobject.py:44](), [pypy/objspace/std/listobject.py:225-226]()

#### Strategy Virtualization

The JIT can virtualize lists when:
1. The strategy is constant across the trace
2. The list doesn't escape the trace
3. All accesses are within trace scope

Specialized strategies enable better virtualization because unwrapped storage allows the JIT to eliminate allocation entirely and operate directly on primitive values.

**Sources:** [pypy/objspace/std/listobject.py:304-307]()

## Range Optimization

Range-like lists receive special treatment through `make_range_list()`:

```python
def make_range_list(space, start, step, length):
    if length <= 0:
        strategy = space.fromcache(EmptyListStrategy)
        storage = strategy.erase(None)
    elif start == 0 and step == 1:
        strategy = space.fromcache(SimpleRangeListStrategy)
        storage = strategy.erase((length,))
    else:
        strategy = space.fromcache(RangeListStrategy)
        storage = strategy.erase((start, step, length))
    return W_ListObject.from_storage_and_strategy(space, storage, strategy)
```

**Sources:** [pypy/objspace/std/listobject.py:47-57]()

### RangeListStrategy Operations

The strategy computes values lazily:

- `getitem(i)`: Returns `start + i * step` (wrapped)
- `length()`: Returns stored `length`
- `pop(0)`: Adjusts to `(start + step, step, length - 1)` and remains a range
- `pop(length-1)`: Adjusts to `(start, step, length - 1)` and remains a range
- `pop(middle)`: Degrades to `IntegerListStrategy`

Overflow handling: When arithmetic operations would overflow, the strategy degrades to `IntegerListStrategy`.

**Sources:** [pypy/objspace/std/test/test_liststrategies.py:388-533]()

### SimpleRangeListStrategy Optimizations

`SimpleRangeListStrategy` is even more efficient for `range(n)`:

- Storage: Single integer `(length,)`
- `getitem(i)`: Returns `i` (wrapped)
- `contains(w_item)`: Fast check if `0 <= item < length`
- `sort()`: No-op (already sorted)

**Sources:** [pypy/objspace/std/test/test_liststrategies.py:417-481]()

## Example: Strategy Transitions

Consider this Python code:

```python
l = []                    # EmptyListStrategy
l.append(1)               # -> IntegerListStrategy
l.append(2)               # IntegerListStrategy (unchanged)
l.append(3.5)             # -> IntOrFloatListStrategy
l.append("hello")         # -> ObjectListStrategy
```

Internally:

1. `[]`: `lstorage = erase(None)`, `strategy = EmptyListStrategy`
2. `append(1)`: Calls `EmptyListStrategy.switch_to_correct_strategy()` → `IntegerListStrategy`, `lstorage = erase([1])`
3. `append(2)`: Stays `IntegerListStrategy`, `lstorage = erase([1, 2])`
4. `append(3.5)`: Detects float, switches to `IntOrFloatListStrategy`, converts storage to packed format
5. `append("hello")`: Incompatible with `IntOrFloatListStrategy`, switches to `ObjectListStrategy`, wraps all values

**Sources:** [pypy/objspace/std/listobject.py:1172-1190](), [pypy/objspace/std/test/test_liststrategies.py:57-93]()

---

