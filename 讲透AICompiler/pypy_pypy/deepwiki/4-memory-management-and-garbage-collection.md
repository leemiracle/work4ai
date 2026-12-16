<!-- source: DeepWiki mcp.deepwiki.com · repo pypy/pypy · page 4 Memory Management and Garbage Collection · fetched 2026-11-17 -->

# Memory Management and Garbage Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rpython/memory/gc/base.py](rpython/memory/gc/base.py)
- [rpython/memory/gc/generation.py](rpython/memory/gc/generation.py)
- [rpython/memory/gc/incminimark.py](rpython/memory/gc/incminimark.py)
- [rpython/memory/gc/inspector.py](rpython/memory/gc/inspector.py)
- [rpython/memory/gc/minimark.py](rpython/memory/gc/minimark.py)
- [rpython/memory/gc/semispace.py](rpython/memory/gc/semispace.py)
- [rpython/memory/gc/test/test_direct.py](rpython/memory/gc/test/test_direct.py)
- [rpython/memory/gc/test/test_object_pinning.py](rpython/memory/gc/test/test_object_pinning.py)
- [rpython/memory/gctransform/framework.py](rpython/memory/gctransform/framework.py)
- [rpython/memory/gctransform/transform.py](rpython/memory/gctransform/transform.py)
- [rpython/memory/gctypelayout.py](rpython/memory/gctypelayout.py)
- [rpython/memory/gcwrapper.py](rpython/memory/gcwrapper.py)
- [rpython/memory/support.py](rpython/memory/support.py)
- [rpython/memory/test/gc_test_base.py](rpython/memory/test/gc_test_base.py)
- [rpython/memory/test/test_support.py](rpython/memory/test/test_support.py)
- [rpython/memory/test/test_transformed_gc.py](rpython/memory/test/test_transformed_gc.py)
- [rpython/rlib/rgc.py](rpython/rlib/rgc.py)
- [rpython/rlib/test/test_rgc.py](rpython/rlib/test/test_rgc.py)
- [rpython/rtyper/llinterp.py](rpython/rtyper/llinterp.py)
- [rpython/rtyper/lltypesystem/llheap.py](rpython/rtyper/lltypesystem/llheap.py)
- [rpython/rtyper/lltypesystem/lloperation.py](rpython/rtyper/lltypesystem/lloperation.py)
- [rpython/rtyper/lltypesystem/opimpl.py](rpython/rtyper/lltypesystem/opimpl.py)
- [rpython/translator/c/database.py](rpython/translator/c/database.py)
- [rpython/translator/c/dlltool.py](rpython/translator/c/dlltool.py)
- [rpython/translator/c/extfunc.py](rpython/translator/c/extfunc.py)
- [rpython/translator/c/funcgen.py](rpython/translator/c/funcgen.py)
- [rpython/translator/c/test/test_database.py](rpython/translator/c/test/test_database.py)
- [rpython/translator/c/test/test_newgc.py](rpython/translator/c/test/test_newgc.py)

</details>



## Purpose and Scope

This document describes PyPy's memory management and garbage collection (GC) system, focusing on the implementation details of the incremental mark-and-sweep collector and related runtime mechanisms. The GC system is responsible for automatic memory reclamation, object lifecycle management, and memory safety.

For information about the JIT's integration with the GC (write barriers in generated code), see [JIT Compiler](#3). For general RPython runtime features, see [RPython Framework](#7).

## System Overview

PyPy's garbage collector is a generational, incremental mark-and-sweep system implemented primarily in `IncrementalMiniMarkGC`. The system manages memory in two generations with support for object pinning, write barriers, and incremental collection to minimize pause times.

```mermaid
graph TB
    subgraph "User API Layer"
        RGCAPI["rgc module<br/>collect(), pin(), unpin()"]
    end
    
    subgraph "GC Transformation (Translation Time)"
        GCTRANSFORM["BaseFrameworkGCTransformer<br/>framework.py"]
        ROOTWALKER["Root Walker<br/>ShadowStackRootWalker"]
    end
    
    subgraph "GC Runtime"
        INCMINIMARK["IncrementalMiniMarkGC<br/>incminimark.py"]
        MINIMARK["MiniMarkGC<br/>minimark.py"]
        GCBASE["GCBase / MovingGCBase<br/>base.py"]
    end
    
    subgraph "Memory Allocation"
        NURSERY["Nursery<br/>(Young Generation)"]
        OLDSPACE["Old Space<br/>(Mark & Sweep)"]
        RAWMALLOC["Raw Malloc<br/>(Large Objects)"]
    end
    
    subgraph "Supporting Systems"
        LAYOUT["TypeLayoutBuilder<br/>gctypelayout.py"]
        ARENA["ArenaCollection<br/>minimarkpage.py"]
        WRITEBARRIER["Write Barriers"]
    end
    
    RGCAPI --> GCTRANSFORM
    GCTRANSFORM --> INCMINIMARK
    GCTRANSFORM --> ROOTWALKER
    INCMINIMARK --> GCBASE
    MINIMARK --> GCBASE
    
    INCMINIMARK --> NURSERY
    INCMINIMARK --> OLDSPACE
    INCMINIMARK --> RAWMALLOC
    
    INCMINIMARK --> ARENA
    GCTRANSFORM --> LAYOUT
    INCMINIMARK --> WRITEBARRIER
    
    ROOTWALKER -.provides roots.-> INCMINIMARK
```

Sources: [rpython/memory/gc/incminimark.py:1-600](), [rpython/memory/gc/base.py:1-200](), [rpython/memory/gctransform/framework.py:1-270](), [rpython/rlib/rgc.py:1-100]()

## Core GC Classes

### Class Hierarchy

```mermaid
graph TB
    GCBASE["GCBase<br/>base.py<br/>Base class for all GCs"]
    MOVINGGC["MovingGCBase<br/>base.py<br/>Base for moving collectors"]
    MINIMARK["MiniMarkGC<br/>minimark.py<br/>Two-generation GC"]
    INCMINIMARK["IncrementalMiniMarkGC<br/>incminimark.py<br/>Incremental collector"]
    SEMISPACE["SemiSpaceGC<br/>semispace.py<br/>Stop-the-world copying"]
    GENERATION["GenerationGC<br/>generation.py<br/>Generational collector"]
    
    GCBASE --> MOVINGGC
    MOVINGGC --> MINIMARK
    MOVINGGC --> SEMISPACE
    MINIMARK --> INCMINIMARK
    SEMISPACE --> GENERATION
    
    GCBASE -.defines.-> MALLOC["malloc()<br/>malloc_varsize()"]
    GCBASE -.defines.-> COLLECT["collect()<br/>setup()"]
    MOVINGGC -.adds.-> BARRIERS["write_barrier()<br/>can_move()"]
    MINIMARK -.adds.-> CARDS["card marking<br/>external_malloc()"]
    INCMINIMARK -.adds.-> INCREMENTAL["collect_step()<br/>major_collection_step()"]
```

Sources: [rpython/memory/gc/base.py:19-150](), [rpython/memory/gc/minimark.py:1-100](), [rpython/memory/gc/incminimark.py:204-283]()

### Key Properties

| Class | Moving | Generational | Incremental | Pinning Support |
|-------|--------|--------------|-------------|-----------------|
| `GCBase` | No | No | No | No |
| `SemiSpaceGC` | Yes | No | No | No |
| `GenerationGC` | Yes | Yes | No | No |
| `MiniMarkGC` | Yes | Yes | No | No |
| `IncrementalMiniMarkGC` | Yes | Yes | Yes | Yes |

Sources: [rpython/memory/gc/base.py:19-30](), [rpython/memory/gc/incminimark.py:204-214]()

## Memory Organization

### Two-Generation Model

The `IncrementalMiniMarkGC` uses a two-generation model with distinct memory regions:

```mermaid
graph LR
    subgraph "Young Generation"
        NURSERY["Nursery<br/>Fixed-size buffer<br/>Default: 4MB"]
        PINNED["Pinned Objects<br/>(stay in nursery)"]
        RAWMALLOC_YOUNG["Raw-malloced<br/>Young Objects<br/>(too large)"]
    end
    
    subgraph "Old Generation"
        MINIMARKPAGE["Small Objects<br/>minimarkpage.py<br/>ArenaCollection"]
        RAWMALLOC_OLD["Large Objects<br/>raw_malloc()"]
    end
    
    NURSERY -->|"minor collection<br/>survives"| MINIMARKPAGE
    NURSERY -->|"minor collection<br/>survives"| RAWMALLOC_OLD
    RAWMALLOC_YOUNG -->|"survives"| RAWMALLOC_OLD
    PINNED -.stays in.-> NURSERY
    
    MINIMARKPAGE -.marked during.-> MAJOR["Major Collection<br/>mark & sweep"]
    RAWMALLOC_OLD -.marked during.-> MAJOR
```

**Memory Regions:**
- **Nursery**: Fast bump-pointer allocation for small objects, cleared on minor collection
- **Pinned Objects**: Young objects that must remain at fixed addresses, stay in nursery
- **Old Space (Small)**: Managed by `ArenaCollection` in pages for efficient allocation
- **Old Space (Large)**: Direct `raw_malloc()` for objects larger than `nonlarge_max`

Sources: [rpython/memory/gc/incminimark.py:80-93](), [rpython/memory/gc/incminimark.py:640-750]()

### Object Headers and GC Flags

Every GC-managed object starts with a header containing type ID and flags:

```mermaid
graph LR
    subgraph "Object Layout"
        HDR["GC Header<br/>tid field<br/>(type ID + flags)"]
        BODY["Object Body<br/>(fields, array data)"]
    end
    
    HDR --> BODY
    
    subgraph "tid Field Structure"
        TYPEID["Lower Half:<br/>Type ID"]
        FLAGS["Upper Half:<br/>GC Flags"]
    end
    
    HDR -.contains.-> TYPEID
    HDR -.contains.-> FLAGS
```

**Key GC Flags** (from [rpython/memory/gc/incminimark.py:99-169]()):

| Flag | Bit Position | Purpose |
|------|--------------|---------|
| `GCFLAG_TRACK_YOUNG_PTRS` | `first_gcflag << 0` | Set on old objects until they contain young pointers |
| `GCFLAG_NO_HEAP_PTRS` | `first_gcflag << 1` | Set on prebuilt objects with no heap pointers |
| `GCFLAG_VISITED` | `first_gcflag << 2` | Set during major collection marking |
| `GCFLAG_HAS_SHADOW` | `first_gcflag << 3` | Nursery object has shadow for id/hash |
| `GCFLAG_HAS_CARDS` | `first_gcflag << 6` | Object uses card marking |
| `GCFLAG_CARDS_SET` | `first_gcflag << 7` | At least one card is marked |
| `GCFLAG_PINNED` | `first_gcflag << 9` | Nursery object is pinned |

Sources: [rpython/memory/gc/incminimark.py:95-169](), [rpython/memory/gc/base.py:215-230]()

## Allocation and Collection

### Allocation Flow

```mermaid
graph TD
    ALLOC_REQUEST["Allocation Request<br/>malloc_fixedsize()"]
    
    CHECK_SIZE{"Size check"}
    CHECK_FINALIZER{"Needs<br/>finalizer?"}
    CHECK_NURSERY{"Fits in<br/>nursery?"}
    
    NURSERY_ALLOC["Bump pointer<br/>in nursery"]
    EXTERNAL_ALLOC["external_malloc()<br/>raw_malloc()"]
    
    CHECK_SPACE{"Enough<br/>space?"}
    COLLECT["collect_and_reserve()<br/>Minor collection"]
    
    REGISTER_FINALIZER["register_finalizer()"]
    ADD_DESTRUCTORS["Add to<br/>young_objects_with_destructors"]
    
    RETURN["Return object"]
    
    ALLOC_REQUEST --> CHECK_FINALIZER
    CHECK_FINALIZER -->|"old-style<br/>finalizer"| EXTERNAL_ALLOC
    CHECK_FINALIZER -->|"no"| CHECK_SIZE
    
    CHECK_SIZE -->|"too large"| EXTERNAL_ALLOC
    CHECK_SIZE -->|"normal"| CHECK_NURSERY
    
    CHECK_NURSERY --> NURSERY_ALLOC
    NURSERY_ALLOC --> CHECK_SPACE
    CHECK_SPACE -->|"yes"| ADD_DESTRUCTORS
    CHECK_SPACE -->|"no"| COLLECT
    COLLECT --> NURSERY_ALLOC
    
    EXTERNAL_ALLOC --> REGISTER_FINALIZER
    REGISTER_FINALIZER --> RETURN
    ADD_DESTRUCTORS --> RETURN
```

Sources: [rpython/memory/gc/incminimark.py:640-693](), [rpython/memory/gc/incminimark.py:696-750]()

### Minor Collection Process

A minor collection evacuates surviving objects from the nursery:

```mermaid
graph TD
    START["_minor_collection()"]
    
    SCAN_ROOTS["Scan Roots<br/>root_walker.walk_roots()"]
    TRACE_PREBUILT["Trace prebuilt_root_objects"]
    
    TRACE_OLD_TO_YOUNG["Trace<br/>old_objects_pointing_to_young"]
    TRACE_PINNED["Trace<br/>old_objects_pointing_to_pinned"]
    
    PROCESS_SHADOWS["Process shadows<br/>nursery_objects_shadows"]
    HANDLE_WEAKREFS["Handle weakrefs"]
    DEAL_WITH_YOUNG_OBJS["Deal with young objects<br/>(finalizers, destructors)"]
    
    UPDATE_BARRIERS["Rebuild nursery_barriers<br/>for next collection"]
    RESET_NURSERY["Reset nursery_free<br/>to nursery start"]
    
    CHECK_THRESHOLD{"Next major<br/>collection<br/>needed?"}
    MAJOR_STEP["major_collection_step()"]
    
    END["Collection complete"]
    
    START --> SCAN_ROOTS
    SCAN_ROOTS --> TRACE_PREBUILT
    TRACE_PREBUILT --> TRACE_OLD_TO_YOUNG
    TRACE_OLD_TO_YOUNG --> TRACE_PINNED
    
    TRACE_PINNED --> PROCESS_SHADOWS
    PROCESS_SHADOWS --> HANDLE_WEAKREFS
    HANDLE_WEAKREFS --> DEAL_WITH_YOUNG_OBJS
    
    DEAL_WITH_YOUNG_OBJS --> UPDATE_BARRIERS
    UPDATE_BARRIERS --> RESET_NURSERY
    RESET_NURSERY --> CHECK_THRESHOLD
    
    CHECK_THRESHOLD -->|"yes"| MAJOR_STEP
    CHECK_THRESHOLD -->|"no"| END
    MAJOR_STEP --> END
```

**Key Functions:**
- `_minor_collection()` - Main entry point [rpython/memory/gc/incminimark.py:840-900]()
- `collect_roots_in_nursery()` - Trace from root set
- `visit_all_objects()` - Process old-to-young pointers
- `deal_with_young_objects()` - Handle finalizers/destructors

Sources: [rpython/memory/gc/incminimark.py:840-1100]()

### Major Collection Phases

The incremental major collection operates in four phases:

```mermaid
stateDiagram-v2
    [*] --> STATE_SCANNING
    STATE_SCANNING --> STATE_MARKING: scan_roots_into_objects_to_trace()
    STATE_MARKING --> STATE_MARKING: marking_step()<br/>(incremental)
    STATE_MARKING --> STATE_SWEEPING: marking complete
    STATE_SWEEPING --> STATE_FINALIZING: sweep_complete()
    STATE_FINALIZING --> STATE_SCANNING: execute_finalizers()
    STATE_SCANNING --> [*]: cycle complete
```

**Phase Descriptions:**

| State | Constant | Description |
|-------|----------|-------------|
| Scanning | `STATE_SCANNING = 0` | Scan roots and build initial gray object list |
| Marking | `STATE_MARKING = 1` | Incrementally mark reachable objects |
| Sweeping | `STATE_SWEEPING = 2` | Free unmarked objects |
| Finalizing | `STATE_FINALIZING = 3` | Execute finalizers on dead objects |

**Key Methods:**
- `major_collection_step()` - Execute one step of major collection [rpython/memory/gc/incminimark.py:1200-1300]()
- `marking_step()` - Mark objects incrementally [rpython/memory/gc/incminimark.py:1350-1450]()
- `sweep_step()` - Free unmarked objects

Sources: [rpython/memory/gc/incminimark.py:175-192](), [rpython/memory/gc/incminimark.py:1200-1450]()

## Write Barriers

Write barriers maintain generational invariants by tracking when old objects point to young objects.

### Write Barrier Mechanism

```mermaid
graph TD
    WRITE["Store pointer<br/>old_obj.field = young_obj"]
    
    CHECK_BARRIER{"GC needs<br/>write barrier?"}
    CHECK_YOUNG{"Object is<br/>in nursery?"}
    
    CALL_BARRIER["write_barrier(old_obj)"]
    CHECK_FLAG{"Has<br/>TRACK_YOUNG_PTRS?"}
    
    CLEAR_FLAG["Clear TRACK_YOUNG_PTRS"]
    ADD_TO_LIST["Add to<br/>old_objects_pointing_to_young"]
    
    STORE["Perform store"]
    END["Complete"]
    
    WRITE --> CHECK_BARRIER
    CHECK_BARRIER -->|"yes"| CHECK_YOUNG
    CHECK_BARRIER -->|"no"| STORE
    
    CHECK_YOUNG -->|"no (old obj)"| CALL_BARRIER
    CHECK_YOUNG -->|"yes"| STORE
    
    CALL_BARRIER --> CHECK_FLAG
    CHECK_FLAG -->|"yes"| CLEAR_FLAG
    CHECK_FLAG -->|"no"| STORE
    
    CLEAR_FLAG --> ADD_TO_LIST
    ADD_TO_LIST --> STORE
    STORE --> END
```

**Implementation Details:**
- JIT generates inline write barrier checks
- `write_barrier()` is inlined for performance [rpython/memory/gctransform/framework.py:531-544]()
- Fast path: check flag, slow path: call `remember_young_pointer()`
- Write barrier is only needed for stores into old objects

Sources: [rpython/memory/gc/incminimark.py:1700-1750](), [rpython/memory/gctransform/framework.py:531-544]()

### Card Marking for Large Arrays

Large arrays use card marking to avoid scanning entire arrays:

```mermaid
graph LR
    subgraph "Large Array Object"
        HDR["Header<br/>GCFLAG_HAS_CARDS"]
        CARD_BYTES["Card Bytes<br/>(bitfield)"]
        ARRAY_DATA["Array Elements"]
    end
    
    subgraph "Card Structure"
        CARD0["Card 0<br/>indices 0-127"]
        CARD1["Card 1<br/>indices 128-255"]
        CARDN["Card N<br/>indices N*128..."]
    end
    
    HDR --> CARD_BYTES
    CARD_BYTES --> ARRAY_DATA
    
    CARD_BYTES -.contains.-> CARD0
    CARD_BYTES -.contains.-> CARD1
    CARD_BYTES -.contains.-> CARDN
```

**Card Marking Properties:**
- Each card covers `card_page_indices` array elements (default: 128) [rpython/memory/gc/incminimark.py:270-275]()
- Cards are stored as bitfield before array data
- `write_barrier_from_array()` marks appropriate card
- During minor collection, only marked cards are scanned
- Reduces scanning overhead for large arrays

Sources: [rpython/memory/gc/incminimark.py:270-275](), [rpython/memory/gc/incminimark.py:1800-1900]()

## Object Pinning

Object pinning allows fixing object addresses temporarily, useful for FFI and external library integration.

### Pinning Architecture

```mermaid
graph TD
    PIN_REQUEST["rgc.pin(obj)"]
    
    CHECK_LOCATION{"Object<br/>location?"}
    CHECK_GCPTR{"Contains<br/>GC pointers?"}
    CHECK_LIMIT{"Below pin<br/>limit?"}
    
    SET_FLAG["Set GCFLAG_PINNED"]
    UPDATE_COUNT["Increment<br/>pinned_objects_in_nursery"]
    
    RETURN_TRUE["Return True<br/>(pinned)"]
    RETURN_FALSE["Return False<br/>(cannot pin)"]
    
    PIN_REQUEST --> CHECK_LOCATION
    CHECK_LOCATION -->|"in nursery"| CHECK_GCPTR
    CHECK_LOCATION -->|"old object"| RETURN_FALSE
    CHECK_LOCATION -->|"prebuilt"| RETURN_FALSE
    
    CHECK_GCPTR -->|"no GC ptrs"| CHECK_LIMIT
    CHECK_GCPTR -->|"has GC ptrs"| RETURN_FALSE
    
    CHECK_LIMIT -->|"below limit"| SET_FLAG
    CHECK_LIMIT -->|"at limit"| RETURN_FALSE
    
    SET_FLAG --> UPDATE_COUNT
    UPDATE_COUNT --> RETURN_TRUE
```

**Pinning Constraints:**
1. Only nursery objects can be pinned [rpython/memory/gc/incminimark.py:2050-2120]()
2. Pinned objects cannot contain GC pointers [rpython/memory/gc/incminimark.py:2070-2080]()
3. Limited by `max_number_of_pinned_objects` [rpython/memory/gc/incminimark.py:516-528]()
4. Pinned objects remain in nursery across minor collections
5. Old objects pointing to pinned objects tracked separately

**Data Structures:**
- `nursery_barriers` - Sorted deque of pinned object addresses [rpython/memory/gc/incminimark.py:422-426]()
- `old_objects_pointing_to_pinned` - Old objects with refs to pinned [rpython/memory/gc/incminimark.py:439-440]()
- `pinned_objects_in_nursery` - Count of currently pinned objects [rpython/memory/gc/incminimark.py:430]()

Sources: [rpython/memory/gc/incminimark.py:2050-2200](), [rpython/memory/gc/test/test_object_pinning.py:1-100]()

## Finalizers and Destructors

PyPy supports multiple finalization mechanisms with defined ordering guarantees.

### Finalizer Types

```mermaid
graph TB
    subgraph "Old-Style Finalizers"
        OLD_FINAL["__del__ method<br/>on object"]
        OLD_QUEUE["run_old_style_finalizers<br/>(deque)"]
    end
    
    subgraph "FinalizerQueue System"
        FQ_CLASS["FinalizerQueue subclass"]
        FQ_REGISTER["register_finalizer(obj)"]
        FQ_NEXT["next_dead()"]
        FQ_TRIGGER["finalizer_trigger()"]
    end
    
    subgraph "Light Finalizers (Destructors)"
        DESTRUCTOR["@must_be_light_finalizer"]
        DESTRUCTOR_LIST["young/old_objects_with_destructors"]
    end
    
    OLD_FINAL -.registered to.-> OLD_QUEUE
    FQ_CLASS -.uses.-> FQ_REGISTER
    FQ_REGISTER -.queues to.-> FQ_NEXT
    FQ_NEXT -.calls.-> FQ_TRIGGER
    
    DESTRUCTOR -.tracked in.-> DESTRUCTOR_LIST
```

**Finalization Properties:**

| Type | Ordering | Can Resurrect | Performance |
|------|----------|---------------|-------------|
| Old-Style `__del__` | Partial | Yes | Slow |
| `FinalizerQueue` | Defined by registration | No | Fast |
| Light Finalizer | None | No | Very Fast |

**Key Methods:**
- `mark_finalizer_to_run()` - Queue object for finalization [rpython/memory/gc/base.py:51-56]()
- `deal_with_young_objects()` - Process young finalizers [rpython/memory/gc/incminimark.py:1050-1100]()
- Finalizers run in `STATE_FINALIZING` phase

Sources: [rpython/memory/gc/base.py:45-65](), [rpython/rlib/rgc.py:541-710](), [rpython/memory/gc/incminimark.py:1050-1100]()

## GC Configuration

### Environment Variables

The GC behavior can be tuned via environment variables read at startup:

| Variable | Default | Purpose |
|----------|---------|---------|
| `PYPY_GC_NURSERY` | 4M or half cache | Nursery size [rpython/memory/gc/incminimark.py:5-7]() |
| `PYPY_GC_NURSERY_DEBUG` | 0 | Fill nursery with garbage for debugging [rpython/memory/gc/incminimark.py:9-10]() |
| `PYPY_GC_INCREMENT_STEP` | nursery_size * 4 | Memory marked per major step [rpython/memory/gc/incminimark.py:12-16]() |
| `PYPY_GC_MAJOR_COLLECT` | 1.82 | Major collection trigger factor [rpython/memory/gc/incminimark.py:18-22]() |
| `PYPY_GC_GROWTH` | 1.4 | Max growth rate between collections [rpython/memory/gc/incminimark.py:24-27]() |
| `PYPY_GC_MAX` | unlimited | Maximum heap size [rpython/memory/gc/incminimark.py:29-32]() |
| `PYPY_GC_MAX_DELTA` | 1/8 total RAM | Max threshold increase [rpython/memory/gc/incminimark.py:35-39]() |
| `PYPY_GC_MIN` | nursery * 8 | Don't collect below this [rpython/memory/gc/incminimark.py:41-44]() |
| `PYPY_GC_DEBUG` | 0 | Enable expensive checks (0/1/2) [rpython/memory/gc/incminimark.py:46-49]() |
| `PYPY_GC_MAX_PINNED` | auto | Max pinned objects [rpython/memory/gc/incminimark.py:51-54]() |

**Reading Configuration:**
```
# From rpython/memory/gc/incminimark.py:459-528
newsize = env.read_from_env('PYPY_GC_NURSERY')
major_coll = env.read_float_from_env('PYPY_GC_MAJOR_COLLECT')
growth = env.read_float_from_env('PYPY_GC_GROWTH')
```

Sources: [rpython/memory/gc/incminimark.py:1-55](), [rpython/memory/gc/incminimark.py:446-528]()

### Translation-Time Parameters

GC parameters can also be set during translation:

```mermaid
graph LR
    TRANSL_PARAMS["TRANSLATION_PARAMS<br/>in GC class"]
    
    subgraph "Key Parameters"
        NURSERY_SIZE["nursery_size:<br/>896*1024"]
        PAGE_SIZE["page_size:<br/>1024*WORD"]
        ARENA_SIZE["arena_size:<br/>65536*WORD"]
        SMALL_THRESHOLD["small_request_threshold:<br/>35*WORD"]
        LARGE_OBJECT["large_object:<br/>(16384+512)*WORD"]
        CARD_INDICES["card_page_indices:<br/>128"]
    end
    
    TRANSL_PARAMS --> NURSERY_SIZE
    TRANSL_PARAMS --> PAGE_SIZE
    TRANSL_PARAMS --> ARENA_SIZE
    TRANSL_PARAMS --> SMALL_THRESHOLD
    TRANSL_PARAMS --> LARGE_OBJECT
    TRANSL_PARAMS --> CARD_INDICES
```

Sources: [rpython/memory/gc/incminimark.py:232-282]()

## GC Transformation

The GC transformation process inserts GC-related operations during translation.

### Transformation Pipeline

```mermaid
graph TD
    RPYTHON["RPython Source"]
    ANNOTATE["Annotation"]
    RTYPE["RTyping"]
    
    GC_TRANSFORM["GC Transformation<br/>BaseFrameworkGCTransformer"]
    
    INSERT_WB["Insert Write Barriers<br/>find_initializing_stores()"]
    INSERT_MALLOC["Transform malloc ops<br/>gct_malloc()"]
    INSERT_COLLECT["Insert GC collect calls"]
    INSERT_ROOTS["Insert Root Stack Ops<br/>gc_enter_roots_frame()"]
    
    ROOT_WALKER["Setup Root Walker<br/>ShadowStackRootWalker"]
    TYPE_LAYOUT["Build Type Layout<br/>TypeLayoutBuilder"]
    
    BACKEND["Backend Code Gen"]
    
    RPYTHON --> ANNOTATE
    ANNOTATE --> RTYPE
    RTYPE --> GC_TRANSFORM
    
    GC_TRANSFORM --> INSERT_WB
    GC_TRANSFORM --> INSERT_MALLOC
    GC_TRANSFORM --> INSERT_COLLECT
    GC_TRANSFORM --> INSERT_ROOTS
    
    GC_TRANSFORM --> ROOT_WALKER
    GC_TRANSFORM --> TYPE_LAYOUT
    
    INSERT_WB --> BACKEND
    INSERT_MALLOC --> BACKEND
    INSERT_COLLECT --> BACKEND
    INSERT_ROOTS --> BACKEND
    ROOT_WALKER -.provides runtime.-> BACKEND
    TYPE_LAYOUT -.provides runtime.-> BACKEND
```

**Key Transformation Classes:**
- `BaseFrameworkGCTransformer` - Main transformer [rpython/memory/gctransform/framework.py:118-270]()
- `ShadowStackRootWalker` - Manages root stack for finding roots
- `TypeLayoutBuilder` - Constructs type metadata [rpython/memory/gctypelayout.py:25-100]()

**Transformation Operations:**
- `gct_malloc` - Transform `malloc` operations [rpython/memory/gctransform/transform.py:100-200]()
- `gct_setfield` - Insert write barriers for field stores
- `find_initializing_stores()` - Optimize away unnecessary barriers [rpython/memory/gctransform/framework.py:64-102]()

Sources: [rpython/memory/gctransform/framework.py:118-270](), [rpython/memory/gctransform/transform.py:1-100]()

## Testing Infrastructure

PyPy includes extensive GC testing infrastructure.

### Test Organization

```mermaid
graph TB
    subgraph "Direct GC Tests"
        DIRECT_TEST["BaseDirectGCTest<br/>test_direct.py"]
        DIRECT_MINI["TestMiniMarkGCSimple"]
        DIRECT_INC["TestIncminimark"]
    end
    
    subgraph "Translated GC Tests"
        TRANS_TEST["GCTest<br/>test_transformed_gc.py"]
        NEWGC_TEST["UsingFrameworkTest<br/>test_newgc.py"]
    end
    
    subgraph "Specialized Tests"
        PIN_TEST["PinningGCTest<br/>test_object_pinning.py"]
        RGCTEST["test_rgc.py<br/>API tests"]
    end
    
    subgraph "Test Helpers"
        ROOTWALKER["DirectRootWalker"]
        LAYOUTBUILDER["TypeLayoutBuilder"]
        LLINTERP["LLInterpreter"]
    end
    
    DIRECT_TEST --> DIRECT_MINI
    DIRECT_TEST --> DIRECT_INC
    DIRECT_TEST --> PIN_TEST
    
    DIRECT_TEST -.uses.-> ROOTWALKER
    DIRECT_TEST -.uses.-> LAYOUTBUILDER
    
    TRANS_TEST -.uses.-> LLINTERP
    NEWGC_TEST -.compiles to C.-> NEWGC_TEST
```

**Test Categories:**

1. **Direct Tests** - Instantiate GC directly without translation [rpython/memory/gc/test/test_direct.py:79-131]()
   - Manually manage root stack
   - Call GC methods directly
   - Fast iteration during development

2. **Transformed Tests** - Test with full GC transformation [rpython/memory/test/test_transformed_gc.py:49-137]()
   - Uses `LLInterpreter`
   - Includes write barriers
   - Tests GC transformer

3. **Compiled Tests** - Compile to C and test [rpython/translator/c/test/test_newgc.py:21-63]()
   - Full translation pipeline
   - Tests actual C code generation
   - Slowest but most realistic

**Key Test Patterns:**
```
# From rpython/memory/gc/test/test_direct.py
class BaseDirectGCTest:
    def setup_method(self, meth):
        self.gc = self.GCClass(config, **GC_PARAMS)
        self.gc.setup()
        self.rootwalker = DirectRootWalker(self)
        self.stackroots = []  # Manually managed roots
```

Sources: [rpython/memory/gc/test/test_direct.py:79-131](), [rpython/memory/test/test_transformed_gc.py:49-137](), [rpython/translator/c/test/test_newgc.py:21-63]()

## GC API Reference

### Public API (rpython.rlib.rgc)

| Function | Purpose | Returns |
|----------|---------|---------|
| `collect(gen=2)` | Trigger GC collection | None |
| `collect_step()` | Single incremental step | State encoding |
| `enable()` | Enable automatic GC | None |
| `disable()` | Disable automatic GC | None |
| `isenabled()` | Check if GC enabled | Bool |
| `pin(obj)` | Pin object at address | Bool (success) |
| `unpin(obj)` | Unpin object | None |
| `can_move(obj)` | Check if object movable | Bool |
| `set_max_heap_size(nbytes)` | Set heap limit | None |

**State Encoding for `collect_step()`:**
```
states = collect_step()
old = rgc.old_state(states)  # Previous state
new = rgc.new_state(states)  # New state  
done = rgc.is_done(states)   # Collection complete?
```

Sources: [rpython/rlib/rgc.py:13-65](), [rpython/rlib/rgc.py:77-158]()

### Internal GC Methods

Key methods in `IncrementalMiniMarkGC`:

| Method | Purpose | File Reference |
|--------|---------|----------------|
| `malloc_fixedsize()` | Allocate fixed-size object | [incminimark.py:640-693]() |
| `malloc_varsize()` | Allocate variable-size object | [incminimark.py:696-750]() |
| `_minor_collection()` | Execute minor collection | [incminimark.py:840-1000]() |
| `major_collection_step()` | One major collection step | [incminimark.py:1200-1300]() |
| `write_barrier()` | Write barrier entry | [incminimark.py:1700-1750]() |
| `pin()` / `unpin()` | Object pinning | [incminimark.py:2050-2200]() |

Sources: [rpython/memory/gc/incminimark.py:640-2200]()

---

