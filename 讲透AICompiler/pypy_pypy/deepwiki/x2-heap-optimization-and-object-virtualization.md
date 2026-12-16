<!-- source: DeepWiki mcp.deepwiki.com · repo pypy/pypy · extra page Heap Optimization and Object Virtualization · fetched 2026-11-17 -->

# Heap Optimization and Object Virtualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rpython/jit/backend/test/test_ll_random.py](rpython/jit/backend/test/test_ll_random.py)
- [rpython/jit/backend/test/test_random.py](rpython/jit/backend/test/test_random.py)
- [rpython/jit/metainterp/optimizeopt/autogenintrules.py](rpython/jit/metainterp/optimizeopt/autogenintrules.py)
- [rpython/jit/metainterp/optimizeopt/heap.py](rpython/jit/metainterp/optimizeopt/heap.py)
- [rpython/jit/metainterp/optimizeopt/info.py](rpython/jit/metainterp/optimizeopt/info.py)
- [rpython/jit/metainterp/optimizeopt/intbounds.py](rpython/jit/metainterp/optimizeopt/intbounds.py)
- [rpython/jit/metainterp/optimizeopt/intutils.py](rpython/jit/metainterp/optimizeopt/intutils.py)
- [rpython/jit/metainterp/optimizeopt/optimizer.py](rpython/jit/metainterp/optimizeopt/optimizer.py)
- [rpython/jit/metainterp/optimizeopt/pure.py](rpython/jit/metainterp/optimizeopt/pure.py)
- [rpython/jit/metainterp/optimizeopt/rewrite.py](rpython/jit/metainterp/optimizeopt/rewrite.py)
- [rpython/jit/metainterp/optimizeopt/shortpreamble.py](rpython/jit/metainterp/optimizeopt/shortpreamble.py)
- [rpython/jit/metainterp/optimizeopt/test/test_intbound.py](rpython/jit/metainterp/optimizeopt/test/test_intbound.py)
- [rpython/jit/metainterp/optimizeopt/test/test_optimizebasic.py](rpython/jit/metainterp/optimizeopt/test/test_optimizebasic.py)
- [rpython/jit/metainterp/optimizeopt/test/test_optimizeheap.py](rpython/jit/metainterp/optimizeopt/test/test_optimizeheap.py)
- [rpython/jit/metainterp/optimizeopt/test/test_optimizeintbound.py](rpython/jit/metainterp/optimizeopt/test/test_optimizeintbound.py)
- [rpython/jit/metainterp/optimizeopt/test/test_optimizeopt.py](rpython/jit/metainterp/optimizeopt/test/test_optimizeopt.py)
- [rpython/jit/metainterp/optimizeopt/test/test_unroll.py](rpython/jit/metainterp/optimizeopt/test/test_unroll.py)
- [rpython/jit/metainterp/optimizeopt/test/test_util.py](rpython/jit/metainterp/optimizeopt/test/test_util.py)
- [rpython/jit/metainterp/optimizeopt/test/test_virtualstate.py](rpython/jit/metainterp/optimizeopt/test/test_virtualstate.py)
- [rpython/jit/metainterp/optimizeopt/test/test_z3checktests.py](rpython/jit/metainterp/optimizeopt/test/test_z3checktests.py)
- [rpython/jit/metainterp/optimizeopt/test/test_z3intbound.py](rpython/jit/metainterp/optimizeopt/test/test_z3intbound.py)
- [rpython/jit/metainterp/optimizeopt/unroll.py](rpython/jit/metainterp/optimizeopt/unroll.py)
- [rpython/jit/metainterp/optimizeopt/virtualize.py](rpython/jit/metainterp/optimizeopt/virtualize.py)
- [rpython/jit/metainterp/optimizeopt/virtualstate.py](rpython/jit/metainterp/optimizeopt/virtualstate.py)
- [rpython/jit/metainterp/optimizeopt/vstring.py](rpython/jit/metainterp/optimizeopt/vstring.py)
- [rpython/jit/metainterp/ruleopt/__init__.py](rpython/jit/metainterp/ruleopt/__init__.py)
- [rpython/jit/metainterp/ruleopt/codegen.py](rpython/jit/metainterp/ruleopt/codegen.py)
- [rpython/jit/metainterp/ruleopt/generate.py](rpython/jit/metainterp/ruleopt/generate.py)
- [rpython/jit/metainterp/ruleopt/parse.py](rpython/jit/metainterp/ruleopt/parse.py)
- [rpython/jit/metainterp/ruleopt/proof.py](rpython/jit/metainterp/ruleopt/proof.py)
- [rpython/jit/metainterp/ruleopt/real.rules](rpython/jit/metainterp/ruleopt/real.rules)
- [rpython/jit/metainterp/ruleopt/test/__init__.py](rpython/jit/metainterp/ruleopt/test/__init__.py)
- [rpython/jit/metainterp/ruleopt/test/test_codegen.py](rpython/jit/metainterp/ruleopt/test/test_codegen.py)
- [rpython/jit/metainterp/ruleopt/test/test_parse.py](rpython/jit/metainterp/ruleopt/test/test_parse.py)
- [rpython/jit/metainterp/ruleopt/test/test_prove.py](rpython/jit/metainterp/ruleopt/test/test_prove.py)
- [rpython/jit/metainterp/test/test_executor.py](rpython/jit/metainterp/test/test_executor.py)

</details>



## Purpose and Scope

This document describes two closely related JIT optimization passes in PyPy: **heap optimization** and **object virtualization**. These optimizations work together to eliminate redundant heap operations and remove unnecessary object allocations by proving that objects never escape their local scope. 

Heap optimization (implemented in `OptHeap`) caches field values, removes redundant loads/stores, and defers memory writes through lazy setfield operations. Object virtualization (implemented in `OptVirtualize`) eliminates heap allocations entirely by keeping objects "virtual" - tracking their field values in the optimizer state rather than in actual memory.

For information about integer bounds analysis and other optimization passes, see [3.2.1](#3.2.1). For loop unrolling and virtual state matching, see [3.2.3](#3.2.3). For the overall JIT optimization pipeline context, see [3.2](#3.2).

**Sources:** [rpython/jit/metainterp/optimizeopt/heap.py:1-50](), [rpython/jit/metainterp/optimizeopt/virtualize.py:1-20]()

## System Architecture Overview

```mermaid
graph TB
    subgraph "JIT Optimization Pipeline"
        INTBOUNDS["OptIntBounds<br/>Integer Analysis"]
        OPTHEAP["OptHeap<br/>Heap Optimization"]
        OPTVIRTUALIZE["OptVirtualize<br/>Object Virtualization"]
        OPTUNROLL["OptUnroll<br/>Loop Unrolling"]
    end
    
    subgraph "Virtual Object Tracking"
        ABSTRACTINFO["AbstractVirtualPtrInfo<br/>Base virtual object info"]
        VIRTUALPTR["VirtualPtrInfo<br/>Virtual instance"]
        ARRAYINFO["ArrayPtrInfo<br/>Virtual array"]
        STRUCTINFO["StructPtrInfo<br/>Virtual struct"]
    end
    
    subgraph "Heap Caching System"
        CACHEDENTRY["AbstractCachedEntry<br/>Cache base class"]
        CACHEDFIELD["CachedField<br/>Field cache"]
        CACHEDARRAYITEMS["CachedArrayItems<br/>Array item cache"]
    end
    
    subgraph "Operations"
        GETFIELD["getfield_gc"]
        SETFIELD["setfield_gc"]
        NEWINST["new_with_vtable"]
        NEWARRAY["new_array"]
    end
    
    INTBOUNDS --> OPTHEAP
    OPTHEAP --> OPTVIRTUALIZE
    OPTVIRTUALIZE --> OPTUNROLL
    
    OPTHEAP --> CACHEDFIELD
    OPTHEAP --> CACHEDARRAYITEMS
    
    OPTVIRTUALIZE --> VIRTUALPTR
    OPTVIRTUALIZE --> ARRAYINFO
    OPTVIRTUALIZE --> STRUCTINFO
    
    VIRTUALPTR --> ABSTRACTINFO
    ARRAYINFO --> ABSTRACTINFO
    STRUCTINFO --> ABSTRACTINFO
    
    GETFIELD --> OPTHEAP
    SETFIELD --> OPTHEAP
    NEWINST --> OPTVIRTUALIZE
    NEWARRAY --> OPTVIRTUALIZE
    
    CACHEDFIELD --> CACHEDENTRY
    CACHEDARRAYITEMS --> CACHEDENTRY
```

**Diagram: Heap Optimization and Virtualization Architecture**

The heap optimization system consists of two main components that work in sequence in the optimization pipeline. `OptHeap` runs first to cache field values and remove redundant operations, then `OptVirtualize` attempts to eliminate allocations entirely by keeping objects virtual.

**Sources:** [rpython/jit/metainterp/optimizeopt/heap.py:1-900](), [rpython/jit/metainterp/optimizeopt/virtualize.py:1-500](), [rpython/jit/metainterp/optimizeopt/info.py:1-200]()

## Heap Optimization (OptHeap)

The `OptHeap` class tracks field and array item values across operations to eliminate redundant reads and combine sequential writes. It maintains two primary cache structures accessed via descriptors.

### Field and Array Caching System

```mermaid
graph TB
    OPTHEAP["OptHeap"]
    
    subgraph "Cache Structures"
        CACHED_FIELDS["cached_fields<br/>Dict[FieldDescr, CachedField]"]
        CACHED_ARRAYITEMS["cached_arrayitems<br/>Dict[ArrayDescr, CachedArrayItems]"]
    end
    
    subgraph "CachedField State"
        CF_INFOS["cached_infos<br/>List[PtrInfo]"]
        CF_STRUCTS["cached_structs<br/>List[Box]"]
        CF_LAZYSET["_lazy_set<br/>ResOperation or None"]
    end
    
    subgraph "CachedArrayItems State"
        CA_ITEMS["cached_items<br/>Dict[index, (infos, boxes)]"]
        CA_LAZYSET["_lazy_setarrayitem<br/>ResOperation or None"]
    end
    
    OPTHEAP --> CACHED_FIELDS
    OPTHEAP --> CACHED_ARRAYITEMS
    
    CACHED_FIELDS --> CF_INFOS
    CACHED_FIELDS --> CF_STRUCTS
    CACHED_FIELDS --> CF_LAZYSET
    
    CACHED_ARRAYITEMS --> CA_ITEMS
    CACHED_ARRAYITEMS --> CA_LAZYSET
```

**Diagram: Heap Cache Structure**

The cache system uses two levels of indirection. The `OptHeap` instance maintains dictionaries keyed by field/array descriptors, which map to `CachedField` or `CachedArrayItems` objects. These cache objects track:

1. **cached_infos/cached_structs**: Lists of pointer info objects and their corresponding boxes that have this field cached
2. **_lazy_set**: A pending setfield/setarrayitem operation that hasn't been emitted yet

**Sources:** [rpython/jit/metainterp/optimizeopt/heap.py:20-50](), [rpython/jit/metainterp/optimizeopt/heap.py:168-200](), [rpython/jit/metainterp/optimizeopt/heap.py:202-250]()

### Lazy Setfield Optimization

Lazy setfield is a key optimization where `SETFIELD_GC` operations are not immediately emitted. Instead, they are stored in the `_lazy_set` field of the cache entry. This allows:

- Eliminating redundant stores (if the same value is written twice)
- Removing dead stores (if a field is written but never read)
- Combining multiple stores into one

```mermaid
sequenceDiagram
    participant Trace
    participant OptHeap
    participant CachedField
    
    Trace->>OptHeap: setfield_gc(p1, v1, descr)
    OptHeap->>CachedField: do_setfield(op)
    Note over CachedField: Store op in _lazy_set<br/>Don't emit yet
    
    Trace->>OptHeap: getfield_gc(p1, descr)
    OptHeap->>CachedField: getfield_from_cache()
    CachedField-->>OptHeap: Return v1 from _lazy_set
    Note over OptHeap: No getfield emitted!
    
    Trace->>OptHeap: setfield_gc(p1, v2, descr)
    OptHeap->>CachedField: do_setfield(op)
    Note over CachedField: Replace _lazy_set with new op<br/>First setfield never emitted
    
    Trace->>OptHeap: guard_true(condition)
    OptHeap->>CachedField: force_lazy_set()
    CachedField->>OptHeap: emit_extra(lazy_set_op)
    Note over OptHeap: Finally emit setfield before guard
```

**Diagram: Lazy Setfield Execution Flow**

The lazy setfield mechanism defers writes until they are necessary (before a guard, before an operation that might alias, or at the end of the trace). This eliminates many redundant stores.

**Sources:** [rpython/jit/metainterp/optimizeopt/heap.py:77-146](), [rpython/jit/metainterp/optimizeopt/heap.py:407-450]()

### Aliasing Analysis

The heap optimizer must determine whether two pointer operations might refer to the same memory location. It uses three aliasing states:

| State | Value | Meaning |
|-------|-------|---------|
| `MUST_ALIAS` | `'m'` | Pointers definitely refer to same object |
| `CANNOT_ALIAS` | `'c'` | Pointers definitely refer to different objects |
| `UNKNOWN_ALIAS` | `'?'` | Aliasing cannot be determined statically |

The aliasing analysis in `possible_aliasing_two_infos()` uses multiple strategies:

1. **Identity check**: Same info object → MUST_ALIAS
2. **Class/length check**: Different known classes or array lengths → CANNOT_ALIAS  
3. **Content check**: Different known field values → CANNOT_ALIAS
4. **Otherwise**: UNKNOWN_ALIAS

When aliasing is unknown, the optimizer must conservatively emit pending lazy setfields to preserve correctness.

**Sources:** [rpython/jit/metainterp/optimizeopt/heap.py:16-18](), [rpython/jit/metainterp/optimizeopt/heap.py:59-75](), [rpython/jit/metainterp/optimizeopt/heap.py:282-350]()

### Key OptHeap Methods

```mermaid
graph LR
    subgraph "OptHeap Main Operations"
        OPT_GETFIELD["optimize_GETFIELD_GC<br/>Check cache first"]
        OPT_SETFIELD["optimize_SETFIELD_GC<br/>Store in lazy_set"]
        OPT_GETARRAY["optimize_GETARRAYITEM_GC<br/>Check cache first"]
        OPT_SETARRAY["optimize_SETARRAYITEM_GC<br/>Store in lazy_set"]
    end
    
    subgraph "Cache Management"
        FORCE_LAZY["force_lazy_setfield<br/>Emit pending stores"]
        CLEAN["clean_caches<br/>Invalidate on side effects"]
        REGISTER["register_info<br/>Add to cached_infos"]
    end
    
    subgraph "Guard Handling"
        FORCE_BEFORE_GUARD["force_all_lazy_setfields_and_arrayitems<br/>Called before guards"]
    end
    
    OPT_GETFIELD --> FORCE_LAZY
    OPT_SETFIELD --> REGISTER
    OPT_GETARRAY --> FORCE_LAZY
    OPT_SETARRAY --> REGISTER
    
    FORCE_BEFORE_GUARD --> FORCE_LAZY
    CLEAN --> FORCE_LAZY
```

**Diagram: OptHeap Method Relationships**

**Sources:** [rpython/jit/metainterp/optimizeopt/heap.py:507-600](), [rpython/jit/metainterp/optimizeopt/heap.py:639-700]()

## Object Virtualization (OptVirtualize)

The `OptVirtualize` pass eliminates heap allocations for objects that never escape their local scope. Instead of creating actual objects in memory, it tracks virtual objects whose field values are stored in the optimizer's state.

### Virtual Object Creation

```mermaid
graph TB
    subgraph "Allocation Operations"
        NEW_VTABLE["NEW_WITH_VTABLE<br/>Create instance"]
        NEW_ARRAY["NEW_ARRAY<br/>Create array"]
        NEW_ARRAY_CLEAR["NEW_ARRAY_CLEAR<br/>Create zeroed array"]
        NEW_STRUCT["NEW<br/>Create struct"]
    end
    
    subgraph "Virtualization Decision"
        CHECK_SIZE["Check array size<br/>reasonable_array_index()"]
        MAKE_VIRTUAL["make_virtual()<br/>make_varray()<br/>make_vstruct()"]
    end
    
    subgraph "Virtual Info Types"
        INSTANCE_INFO["InstancePtrInfo<br/>is_virtual=True"]
        ARRAY_INFO["ArrayPtrInfo<br/>is_virtual=True"]
        STRUCT_INFO["StructPtrInfo<br/>is_virtual=True"]
        ARRAY_STRUCT_INFO["ArrayStructInfo<br/>is_virtual=True"]
    end
    
    NEW_VTABLE --> MAKE_VIRTUAL
    NEW_ARRAY --> CHECK_SIZE
    CHECK_SIZE --> MAKE_VIRTUAL
    NEW_ARRAY_CLEAR --> CHECK_SIZE
    NEW_STRUCT --> MAKE_VIRTUAL
    
    MAKE_VIRTUAL --> INSTANCE_INFO
    MAKE_VIRTUAL --> ARRAY_INFO
    MAKE_VIRTUAL --> STRUCT_INFO
    MAKE_VIRTUAL --> ARRAY_STRUCT_INFO
```

**Diagram: Virtual Object Creation Flow**

When an allocation operation is encountered, `OptVirtualize` attempts to create a virtual object instead. The operation is replaced with one that has virtual info attached, and the allocation itself is not emitted. Field/element values are tracked in the info object's internal state.

**Sources:** [rpython/jit/metainterp/optimizeopt/virtualize.py:20-60](), [rpython/jit/metainterp/optimizeopt/virtualize.py:90-150]()

### Escape Analysis and Forcing

Virtual objects must be "forced" (materialized into actual heap allocations) when they escape:

1. **Passed to non-pure calls**: Functions might store the object elsewhere
2. **Stored in non-virtual objects**: Creates an escape path
3. **Returned from the trace**: Must exist in memory for caller
4. **Used in operations that require real pointers**: Some operations can't work with virtual objects

The forcing mechanism is implemented in `force_box()` methods on info classes:

```mermaid
sequenceDiagram
    participant Optimizer
    participant VirtualInfo
    participant OptEarlyForce
    
    Note over Optimizer: Need real pointer for operation
    Optimizer->>VirtualInfo: force_box(op)
    
    alt Object is still virtual
        VirtualInfo->>VirtualInfo: Check if immutable + const fields
        alt Immutable with constants
            VirtualInfo->>Optimizer: constant_fold(op)
            Note over VirtualInfo: Convert to ConstPtr
        else Must materialize
            VirtualInfo->>OptEarlyForce: emit_allocation(opinfo)
            OptEarlyForce->>OptEarlyForce: Emit NEW operation
            OptEarlyForce->>OptEarlyForce: Emit SETFIELDs for all fields
            OptEarlyForce-->>VirtualInfo: Return real box
            Note over VirtualInfo: Mark as_is_virtual=False
        end
    else Already forced
        VirtualInfo-->>Optimizer: Return existing box
    end
```

**Diagram: Virtual Object Forcing Process**

**Sources:** [rpython/jit/metainterp/optimizeopt/info.py:137-200](), [rpython/jit/metainterp/optimizeopt/optimizer.py:305-365]()

### Virtual Object Field Access Optimization

When fields are accessed on virtual objects, no actual memory operations occur:

```python
# Original trace:
p1 = new_with_vtable(ConstClass(Node))  # Allocation
setfield_gc(p1, i0, descr=valuedescr)    # Store
i1 = getfield_gc(p1, descr=valuedescr)   # Load
# ... p1 never escapes ...

# After virtualization:
# (no operations emitted, i1 = i0 is tracked in optimizer state)
```

The `optimize_GETFIELD_GC` method in `OptVirtualize` checks if the target is virtual and returns the cached field value directly without emitting any operation.

**Sources:** [rpython/jit/metainterp/optimizeopt/virtualize.py:180-220](), [rpython/jit/metainterp/optimizeopt/virtualize.py:260-300]()

## Virtual Object Information System

The info classes in `info.py` represent knowledge about pointer values, including virtual object state.

### AbstractVirtualPtrInfo Hierarchy

```mermaid
classDiagram
    class AbstractInfo {
        +force_box(op, optforce)
        +is_virtual()
    }
    
    class PtrInfo {
        +is_nonnull()
        +is_null()
        +get_descr()
        +getnullness()
    }
    
    class NonNullPtrInfo {
        +last_guard_pos
        +mark_last_guard()
        +get_last_guard()
    }
    
    class AbstractVirtualPtrInfo {
        +_is_virtual
        +descr
        +force_box()
        +is_virtual()
    }
    
    class AbstractStructPtrInfo {
        +_fields
        +getfield()
        +setfield()
        +init_fields()
    }
    
    class VirtualPtrInfo {
        +_known_class
    }
    
    class ArrayPtrInfo {
        +_items
        +lenbound
        +getitem()
        +setitem()
    }
    
    AbstractInfo <|-- PtrInfo
    PtrInfo <|-- NonNullPtrInfo
    NonNullPtrInfo <|-- AbstractVirtualPtrInfo
    AbstractVirtualPtrInfo <|-- AbstractStructPtrInfo
    AbstractStructPtrInfo <|-- VirtualPtrInfo
    AbstractVirtualPtrInfo <|-- ArrayPtrInfo
```

**Diagram: Virtual Object Info Class Hierarchy**

**Sources:** [rpython/jit/metainterp/optimizeopt/info.py:17-200](), [rpython/jit/metainterp/optimizeopt/info.py:400-600]()

### Field Storage in Virtual Objects

Virtual instances and structs store their fields in the `_fields` list, indexed by field descriptor:

- Each element corresponds to a field position
- Stores the box/const representing the field value
- Initially filled with `None` (unknown) or default constants
- Updated by setfield operations during optimization

Virtual arrays store elements in the `_items` dictionary:

- Keys are integer indices
- Values are boxes/consts representing array elements
- Not all indices need to be present (sparse representation)
- Unknown indices return `None`

**Sources:** [rpython/jit/metainterp/optimizeopt/info.py:596-700](), [rpython/jit/metainterp/optimizeopt/info.py:800-900]()

## Integration with Optimization Pipeline

The heap and virtualization passes integrate tightly with other optimizer components:

### Interaction with IntBounds

The integer bounds optimizer (`OptIntBounds`) runs before heap optimization. When virtual arrays are created, their lengths are tracked as `IntBound` objects in the `lenbound` field, allowing the optimizer to:

- Eliminate bounds checks when index is provably in range
- Remove `ARRAYLEN_GC` operations on virtual arrays
- Optimize loops that iterate over virtual arrays

**Sources:** [rpython/jit/metainterp/optimizeopt/info.py:811-850]()

### Interaction with OptUnroll  

The loop unrolling pass (`OptUnroll`) needs to export and import virtual state between preamble and peeled loop. The `VirtualStateConstructor` creates abstract representations of virtual objects that can be matched across iterations.

```mermaid
graph LR
    subgraph "Preamble"
        PREAMBLE_VIRTUAL["Virtual objects<br/>in preamble"]
        EXPORT["export_state()<br/>VirtualState"]
    end
    
    subgraph "Peeled Loop"
        IMPORT["import_state()<br/>Match virtual states"]
        LOOP_VIRTUAL["Virtual objects<br/>in loop"]
    end
    
    subgraph "VirtualState Matching"
        VIRTUALSTATE["VirtualState<br/>Abstract representation"]
        MATCH["generalization_of()<br/>Check compatibility"]
    end
    
    PREAMBLE_VIRTUAL --> EXPORT
    EXPORT --> VIRTUALSTATE
    VIRTUALSTATE --> MATCH
    MATCH --> IMPORT
    IMPORT --> LOOP_VIRTUAL
```

**Diagram: Virtual State Export/Import for Loop Unrolling**

**Sources:** [rpython/jit/metainterp/optimizeopt/unroll.py:100-150](), [rpython/jit/metainterp/optimizeopt/virtualstate.py:1-100]()

### Pending Fields and Resume Data

Before emitting guard operations, the optimizer must ensure all virtual object state is properly recorded in resume data. The `pendingfields` mechanism tracks:

- Virtual objects that need to be included in the guard's failargs
- Their current field values
- Lazy setfields that must be forced

The `ResumeDataVirtualAdder` class walks virtual object graphs to generate complete resume information, allowing deoptimization to reconstruct the heap state if the guard fails.

**Sources:** [rpython/jit/metainterp/optimizeopt/optimizer.py:722-752](), [rpython/jit/metainterp/optimizeopt/heap.py:787-850]()

## Example Transformations

### Example 1: Simple Virtual Object Elimination

```
# Before optimization:
[i0]
p1 = new_with_vtable(ConstClass(Node))
setfield_gc(p1, i0, descr=valuedescr)
i1 = getfield_gc(p1, descr=valuedescr)
i2 = int_add(i1, 1)
escape_n(i2)
jump(i0)

# After virtualization:
[i0]
i2 = int_add(i0, 1)
escape_n(i2)
jump(i0)
```

The `new_with_vtable`, `setfield_gc`, and `getfield_gc` operations are completely eliminated because `p1` never escapes.

**Sources:** [rpython/jit/metainterp/optimizeopt/test/test_optimizeheap.py:100-200]()

### Example 2: Forced Virtual Object

```
# Before optimization:
[i0]
p1 = new_with_vtable(ConstClass(Node))
setfield_gc(p1, i0, descr=valuedescr)
escape_r(p1)  # p1 escapes!
jump(i0)

# After virtualization:
[i0]
p1 = new_with_vtable(ConstClass(Node))
setfield_gc(p1, i0, descr=valuedescr)
escape_r(p1)
jump(i0)
```

The virtual object must be forced because it escapes through `escape_r`. The allocation and store remain in the optimized trace.

**Sources:** [rpython/jit/metainterp/optimizeopt/test/test_optimizeheap.py:300-400]()

### Example 3: Virtual Array with Known Length

```
# Before optimization:
[i0]
p1 = new_array(3, descr=arraydescr)
setarrayitem_gc(p1, 0, i0, descr=arraydescr)
setarrayitem_gc(p1, 1, 10, descr=arraydescr)
i1 = getarrayitem_gc(p1, 0, descr=arraydescr)
i2 = getarrayitem_gc(p1, 1, descr=arraydescr)
i3 = int_add(i1, i2)
escape_n(i3)
jump(i0)

# After virtualization:
[i0]
i3 = int_add(i0, 10)
escape_n(i3)
jump(i0)
```

The array allocation and all array operations are eliminated. The length (3) and element values are tracked in the `ArrayPtrInfo` object.

**Sources:** [rpython/jit/metainterp/optimizeopt/test/test_optimizeheap.py:500-600]()

### Example 4: Lazy Setfield Elimination

```
# Before optimization:
[p0]
setfield_gc(p0, 5, descr=valuedescr)
setfield_gc(p0, 10, descr=valuedescr)  # Overwrites previous!
i0 = getfield_gc(p0, descr=valuedescr)
escape_n(i0)
jump(p0)

# After heap optimization:
[p0]
setfield_gc(p0, 10, descr=valuedescr)
escape_n(10)
jump(p0)
```

The first `setfield_gc(p0, 5)` is never emitted because it's immediately overwritten. The second one is stored in `_lazy_set` and only emitted when needed (before the jump in this case).

**Sources:** [rpython/jit/metainterp/optimizeopt/test/test_optimizeheap.py:1000-1100]()

---

