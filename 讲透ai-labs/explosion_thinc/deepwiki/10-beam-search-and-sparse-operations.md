<!-- source: DeepWiki mcp.deepwiki.com · repo explosion/thinc · page 10 Beam Search and Sparse Operations · fetched 2026-11-19 -->

# Beam Search and Sparse Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/benchmarks/mappers.py](examples/benchmarks/mappers.py)
- [thinc/backends/cblas.pxd](thinc/backends/cblas.pxd)
- [thinc/backends/cblas.pyx](thinc/backends/cblas.pyx)
- [thinc/backends/linalg.pyx](thinc/backends/linalg.pyx)
- [thinc/extra/search.pxd](thinc/extra/search.pxd)
- [thinc/extra/search.pyx](thinc/extra/search.pyx)
- [thinc/extra/tests/c_test_search.pyx](thinc/extra/tests/c_test_search.pyx)
- [thinc/layers/premap_ids.pyx](thinc/layers/premap_ids.pyx)
- [thinc/layers/sparselinear.pyx](thinc/layers/sparselinear.pyx)
- [thinc/tests/layers/test_mappers.py](thinc/tests/layers/test_mappers.py)

</details>



This page documents the lower-level, performance-critical subsystems in the `thinc/extra` and related modules: the `Beam` and `MaxViolation` Cython classes used for structured prediction, the `CBlas` Cython interface to the BLIS linear algebra library, the `SparseLinear` Cython layer, and the `premap_ids` utility layer. These components are compiled as C++ extensions at build time (see page [2.2](#2.2) for build details). For the general layer API and higher-level combinators, see page [6](#6).

---

## Overview

The modules covered here share a common theme: they are implemented in Cython for performance-critical paths that pure Python or NumPy would not handle efficiently. They are used in structured prediction pipelines (beam search), sparse feature-weight scoring (SparseLinear), integer remapping (premap_ids), and low-level BLAS dispatch (CBlas).

**Module map:**

```mermaid
graph TD
    subgraph "thinc/extra"
        search["search.pyx\nBeam, MaxViolation"]
    end
    subgraph "thinc/layers"
        sparselinear["sparselinear.pyx\nSparseLinear.v1, SparseLinear.v2"]
        premap["premap_ids.pyx\npremap_ids.v1"]
    end
    subgraph "thinc/backends"
        cblas["cblas.pyx / cblas.pxd\nCBlas"]
        numpyops["numpy_ops.pyx\nNumpyOps"]
    end
    cblas --> numpyops
    sparselinear --> registry["thinc.config.registry"]
    premap --> registry
```

Sources: [thinc/extra/search.pyx:1-10](), [thinc/layers/sparselinear.pyx:1-12](), [thinc/layers/premap_ids.pyx:1-12](), [thinc/backends/cblas.pyx:1-10]()

---

## Beam Search

### Data Structures

The beam search implementation lives in `thinc/extra/search.pyx` and its header `thinc/extra/search.pxd`. The key C-level types are:

| Type | Definition | Purpose |
|------|-----------|---------|
| `weight_t` | `float` | Score type for states and transitions |
| `class_t` | `uint64_t` | Class/action identifier |
| `hash_t` | `uint64_t` | State hash type for deduplication |
| `Entry` | `pair[weight_t, size_t]` | Priority queue entry (score, move_id) |
| `Queue` | `priority_queue[Entry]` | Max-heap for candidate expansions |
| `_State` | C struct | Single beam state: `content`, `score`, `loss`, `is_done`, `hist` |

The `_State` struct holds a `void* content` pointer, meaning the actual problem state is opaque to the `Beam` class and is managed by caller-supplied function pointers.

Function pointer typedefs control the lifecycle and transitions of states:

| Typedef | Signature | Role |
|---------|-----------|------|
| `init_func_t` | `(Pool, int n, void* extra) -> void*` | Allocate and initialize a state |
| `del_func_t` | `(Pool, void* state, void* extra) -> int` | Deallocate a state |
| `trans_func_t` | `(void* dest, void* src, class_t clas, void* extra) -> int` | Apply a transition |
| `finish_func_t` | `(void* state, void* extra) -> int` | Check if state is terminal |
| `hash_func_t` | `(void* state, void* extra) -> hash_t` | Hash a state for deduplication |

Sources: [thinc/extra/search.pxd:1-30]()

---

### The `Beam` Class

`Beam` [thinc/extra/search.pxd:37-72]() is a Cython extension class that maintains a fixed-width collection of candidate states during structured prediction decoding.

**Constructor parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `nr_class` | `class_t` | Number of possible actions/classes per step |
| `width` | `class_t` | Maximum number of states in the beam |
| `min_density` | `weight_t` | If > 0, prune candidates below this probability mass |

**Key attributes (Python-readable):**

- `score` — score of the best (top) state
- `min_score` — score of the worst state in the beam
- `loss` — loss of the top state
- `probs` — softmax of all state scores
- `histories` — list of action sequences leading to each state
- `is_done` — whether all states are terminal
- `size` — current number of active states

**Internal memory layout:**

The beam allocates two pools of `_State` arrays (`_states` and `_parents`) and three 2D arrays indexed `[beam_slot][class]`:

- `scores[i][j]` — score for applying class `j` at slot `i`
- `is_valid[i][j]` — whether class `j` is a valid action at slot `i`
- `costs[i][j]` — cost of applying class `j` at slot `i` (for training)

Sources: [thinc/extra/search.pyx:12-35](), [thinc/extra/search.pxd:37-52]()

---

### Beam Lifecycle

**Diagram: Beam Step Sequence**

```mermaid
sequenceDiagram
    participant "Caller" as caller
    participant "Beam" as beam
    participant "_fill()" as fill
    participant "Queue" as queue

    caller->>beam: "initialize(init_func, del_func, n, extra)"
    Note over beam: "Allocates _states and _parents\nvia init_func"
    loop "Each decoding step"
        caller->>beam: "set_cell / set_row / set_table\n(populate scores, is_valid, costs)"
        caller->>beam: "advance(transition_func, hash_func, extra)"
        beam->>fill: "_fill(queue, scores, is_valid)"
        fill->>queue: "Push score+class pairs"
        queue-->>beam: "Pop top-k candidates"
        Note over beam: "Swap _states/_parents\nApply transition_func\nDeduplicate via hash_func\nAppend clas to histories[i]"
        caller->>beam: "check_done(finish_func, extra)"
        Note over beam: "Sets _states[i].is_done\nSets beam.is_done if all done"
    end
```

Sources: [thinc/extra/search.pyx:78-168]()

---

### `initialize`

[thinc/extra/search.pyx:78-82]()

```
cdef int initialize(self, init_func_t init_func, del_func_t del_func, int n, void* extra_args)
```

Calls `init_func` for each slot in `_states` and `_parents`, allocating `2 * width` state objects total. Stores `del_func` for use in `__dealloc__`.

---

### `advance`

[thinc/extra/search.pyx:89-155]()

The core beam step. Swaps `_states` ↔ `_parents`, then:

1. Calls `_fill()` to build a max-heap of (score, move_id) pairs from the current states.
2. Pops candidates in order. For each, decodes the parent slot (`move_id / nr_class`) and class (`move_id % nr_class`).
3. If the parent is already done, copies it forward unchanged.
4. Otherwise, applies `transition_func(dest, src, clas, extra)` to produce a new state, computes its hash, skips duplicates, and records the action in `histories[i]`.
5. Accumulates `loss` from `costs[p_i][clas]`.
6. Resets score/cost/is_valid tables to zero for the next step.

---

### `_fill` and `min_density` Pruning

[thinc/extra/search.pyx:169-215]()

`_fill` populates the priority queue. If `min_density == 0.0`, all valid candidates are enqueued without pruning. If `min_density > 0`, a softmax is computed over all candidate scores, and only candidates whose probability exceeds `(1/Z) * min_density` are enqueued. This is a density-based beam pruning strategy.

For already-finished states, the score is boosted by `score + score/t` (path average, following the TACL '13 paper convention).

Sources: [thinc/extra/search.pyx:169-215]()

---

### `check_done`

[thinc/extra/search.pyx:157-167]()

Iterates over all active states and calls `finish_func(state.content, extra)` for each that is not already marked done. Sets `beam.is_done = True` if all states are terminal.

---

### The `MaxViolation` Class

`MaxViolation` [thinc/extra/search.pxd:75-90]() implements the **maximum violation** update rule for structured perceptron/beam training. It tracks the largest margin violation between a predicted beam and a gold beam across decoding steps.

**Key attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `p_score` | `weight_t` | Best predicted state score at max violation |
| `g_score` | `weight_t` | Best gold state score at max violation |
| `delta` | `weight_t` | Score difference (p_score - g_score) at max violation |
| `cost` | `weight_t` | Loss at the max violation step |
| `p_hist` | `list` | Action history of the best predicted state |
| `g_hist` | `list` | Action history of the best gold state |
| `Z` / `gZ` | `double` | Partition functions for probability computation |
| `p_probs` / `g_probs` | `list` | Per-state probabilities (for CRF variant) |

**Methods:**

- `check(pred: Beam, gold: Beam)` — Updates if the best predicted state has nonzero loss and the current margin exceeds the stored delta. Computes `Z` from all high-loss predicted states plus zero-loss gold states.
- `check_crf(pred: Beam, gold: Beam)` — CRF variant that collects distributions over all losing predicted states and all gold states, computing gradients as `P(model) - P(truth)`.

Sources: [thinc/extra/search.pyx:218-303](), [thinc/extra/search.pxd:75-90]()

---

## The `CBlas` Interface

### Purpose

`thinc/backends/cblas.pyx` and its header `thinc/backends/cblas.pxd` provide a stable, ABI-safe Cython wrapper around BLAS function pointers. Rather than calling into BLIS directly from every Cython module, `CBlas` centralizes pointer dispatch and allows external callers (e.g. PyTorch's allocator integration) to replace individual BLAS functions.

### `BlasFuncs` Struct

[thinc/backends/cblas.pyx:7-11]()

The internal C struct holds three function pointers:

| Field | Type | BLAS Operation |
|-------|------|---------------|
| `daxpy` | `daxpy_ptr` | Double-precision `y = alpha*x + y` |
| `saxpy` | `saxpy_ptr` | Single-precision `y = alpha*x + y` |
| `sgemm` | `sgemm_ptr` | Single-precision matrix multiply |

### `CBlas` Class

[thinc/backends/cblas.pxd:22-24]()

```cython
cdef class CBlas:
    cdef shared_ptr[BlasFuncs] ptr
```

The `CBlas` constructor initializes the struct with BLIS implementations (`blis.cy.daxpy`, `blis.cy.saxpy`, `blis.cy.sgemm`) wrapped in a `shared_ptr<BlasFuncs>`. The `shared_ptr` allows safe sharing of the struct across Cython modules without ownership ambiguity.

### Standalone Accessor Functions

[thinc/backends/cblas.pxd:32-37]()

Rather than exposing `daxpy`, `saxpy`, and `sgemm` as methods on `CBlas`, they are standalone `cdef` functions:

```
cdef daxpy_ptr daxpy(CBlas cblas) noexcept nogil
cdef saxpy_ptr saxpy(CBlas cblas) noexcept nogil
cdef sgemm_ptr sgemm(CBlas cblas) noexcept nogil
cdef void set_daxpy(CBlas cblas, daxpy_ptr daxpy) noexcept nogil
cdef void set_saxpy(CBlas cblas, saxpy_ptr saxpy) noexcept nogil
cdef void set_sgemm(CBlas cblas, sgemm_ptr sgemm) noexcept nogil
```

**Why standalone?** If these were methods, Cython would generate a vtable. Adding new BLAS functions in the future would change the vtable layout and break the ABI. Standalone functions avoid this. See [thinc/backends/cblas.pxd:26-31]() for the comment explaining this design.

**Diagram: CBlas Architecture**

```mermaid
graph TD
    blis["blis.cy\n(BLIS Python bindings)"]
    BlasFuncs["BlasFuncs struct\n{daxpy_ptr, saxpy_ptr, sgemm_ptr}"]
    shared_ptr["shared_ptr[BlasFuncs]"]
    CBlas["CBlas\n(Cython class)\ncblas.pyx"]
    accessors["Standalone cdef functions\ndaxpy(CBlas), saxpy(CBlas), sgemm(CBlas)\nset_daxpy(), set_saxpy(), set_sgemm()"]
    NumpyOps["NumpyOps\nnumpy_ops.pyx"]

    blis --> BlasFuncs
    BlasFuncs --> shared_ptr
    shared_ptr --> CBlas
    CBlas --> accessors
    accessors --> NumpyOps
```

Sources: [thinc/backends/cblas.pyx:1-42](), [thinc/backends/cblas.pxd:1-37]()

---

## SparseLinear Layer

### Overview

`thinc/layers/sparselinear.pyx` implements a sparse linear layer that maps sparse feature vectors (represented as `(keys, values, lengths)` tuples) to dense output scores. This is useful for NLP pipelines where features are high-dimensional hash-trick bags of words. For the dense embedding alternatives, see page [6.2](#6.2).

### Input Format

The layer accepts a tuple `(keys, values, lengths)`:

| Array | dtype | Shape | Description |
|-------|-------|-------|-------------|
| `keys` | `uint64` | `(total_features,)` | Feature identifiers (hashed) |
| `values` | `float32` | `(total_features,)` | Feature weights |
| `lengths` | `int32` | `(batch_size,)` | Number of features per item |

This packed format mirrors the `Ragged` type described in page [3.2](#3.2).

### Registered Versions

Two versions are registered under `registry.layers`:

| Name | Function | `v1_indexing` | Notes |
|------|----------|--------------|-------|
| `SparseLinear.v1` | `SparseLinear` | `True` | Bug-compatible; weight index uses bitwise AND, restricts effective weight range |
| `SparseLinear.v2` | `SparseLinear_v2` | `False` | Corrected; weight index uses modulo, uses full weight matrix |

The `v1_indexing` attribute controls how the hashed key is mapped to a weight matrix index. See [thinc/layers/sparselinear.pyx:127-128]() for the original bug note (issue #752).

### Parameters and Dimensions

| Parameter/Dim | Description |
|--------------|-------------|
| `W` | Weight matrix, shape `(nO * length,)` (flat) |
| `b` | Bias vector, shape `(nO,)` |
| `nO` | Output width |
| `length` | Weight table size (default `2**18 = 262144`) |

### Forward Pass

[thinc/layers/sparselinear.pyx:48-94]()

The forward function dispatches on whether `keys` is a GPU (CuPy) array or CPU (NumPy) array:

- **CPU path** (`_begin_cpu_update`): Calls the C-level `set_scoresC` function directly.
- **GPU path** (`_begin_gpu_update`): Copies arrays to CPU, runs `_begin_cpu_update`, then moves results back to GPU. No GPU-native implementation exists.

**Diagram: SparseLinear Forward Pass**

```mermaid
flowchart TD
    input["Input:\nkeys uint64, values float32, lengths int32"]
    dispatch{"is_cupy_array(keys)?"}
    gpu["_begin_gpu_update()\nkeys.get(), values.get(), lengths.get()"]
    cpu["_begin_cpu_update()\nnp.ndarray keys, values, lengths"]
    setScoresC["set_scoresC() noexcept nogil\nMurmurHash3 x2 per key\nAccumulates W[idx1+clas]*val + W[idx2+clas]*val"]
    bias["scores += b"]
    output["Output: scores float32 shape (batch, nO)"]
    backprop["_finish_linear_update callable\nsetGradientC() + inc_grad(W, b)"]

    input --> dispatch
    dispatch -- "yes" --> gpu
    dispatch -- "no" --> cpu
    gpu --> cpu
    cpu --> setScoresC
    cpu --> bias
    setScoresC --> output
    output --> backprop
```

Sources: [thinc/layers/sparselinear.pyx:48-94]()

### Hashing

[thinc/layers/sparselinear.pyx:189-216]()

Each key is hashed **twice** with `MurmurHash3_x86_32_uint64(key, seed=0)` and `MurmurHash3_x86_32_uint64(key, seed=1)`. The two hash values are mapped to weight indices, and both contributions are accumulated into the output score. This double-hashing reduces collisions.

**v2 indexing** (correct):
```
idx1 = hash1 % nr_weight
scores[clas] += weights[(clas * nr_weight) + idx1] * value
```

**v1 indexing** (legacy, restricted range):
```
idx1 = hash1 & (nr_weight - 1)
scores[clas] += weights[idx1 + clas] * value
```

### Backpropagation

[thinc/layers/sparselinear.pyx:97-124]()

`_finish_linear_update` is a callable class (not a closure, to avoid pickle errors) that stores references to `model`, `keys`, `values`, and `lengths`. On call with `d_scores`:

1. Calls `set_gradientC` to compute sparse weight gradients.
2. Accumulates bias gradients by summing `d_scores` over the batch.
3. Calls `model.inc_grad("W", d_weights)` and `model.inc_grad("b", d_bias)`.
4. Returns `(keys, values, lengths)` as the upstream gradient (the input representation is treated as fixed).

---

## `premap_ids` Layer

### Purpose

[thinc/layers/premap_ids.pyx:36-59]()

`premap_ids` is a `Model` layer registered as `premap_ids.v1` that remaps integer inputs through a fixed dictionary before they reach an embedding layer. It is a faster alternative to `remap_ids` for `Dict[int, int]` mappings, using a Cython `PreshMap` instead of Python dict lookup.

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `mapping_table` | `Mapping[int, int]` | Integer-to-integer remapping |
| `default` | `int` | Value for keys not in the table (default `0`) |
| `column` | `Optional[int]` | If set, selects a column from a 2D input array |

### Forward Pass

[thinc/layers/premap_ids.pyx:62-81]()

1. Extracts the relevant input (full array, or a single column if `column` is set).
2. Converts to NumPy via `to_numpy` (CuPy arrays are copied to CPU).
3. Calls the Cython `lookup` function which iterates over the key array and looks each up in the `PreshMap`.
4. Reshapes the result to `(-1, 1)` and converts back to the model's array type.

The backward pass returns an empty array of the same shape as `dY` — the layer has no trainable parameters and no meaningful upstream gradient.

### Relationship to `remap_ids`

`premap_ids.v1` and `remap_ids_v2` produce identical outputs. The performance difference is that `premap_ids` uses `PreshMap` (a Cython hash map) for lookups and is compiled, while `remap_ids_v2` uses a Python dict. See [thinc/tests/layers/test_mappers.py:35-43]() for the equivalence test.

Sources: [thinc/layers/premap_ids.pyx:1-81](), [thinc/tests/layers/test_mappers.py:1-57]()

---

## Component Summary

**Diagram: Key Classes and Their Locations**

```mermaid
graph LR
    subgraph "thinc/extra/search.pyx"
        Beam["Beam\nnr_class, width, min_density\ninitialize(), advance(), check_done()"]
        MaxViolation["MaxViolation\ncheck(), check_crf()\np_hist, g_hist, delta, Z, gZ"]
        _State["_State (C struct)\ncontent, score, loss, is_done"]
        Beam --> _State
        MaxViolation --> Beam
    end
    subgraph "thinc/backends/cblas.pyx"
        CBlas["CBlas\nshared_ptr[BlasFuncs]"]
        BlasFuncs["BlasFuncs (C struct)\ndaxpy_ptr, saxpy_ptr, sgemm_ptr"]
        CBlas --> BlasFuncs
    end
    subgraph "thinc/layers/sparselinear.pyx"
        SL1["SparseLinear.v1\nv1_indexing=True"]
        SL2["SparseLinear.v2\nv1_indexing=False"]
        fwd["forward()\n_begin_cpu_update / _begin_gpu_update"]
        finish["_finish_linear_update\ninc_grad(W, b)"]
        SL1 --> fwd
        SL2 --> fwd
        fwd --> finish
    end
    subgraph "thinc/layers/premap_ids.pyx"
        premap["premap_ids.v1\nPreshMap lookup"]
    end
```

Sources: [thinc/extra/search.pyx:1-303](), [thinc/backends/cblas.pyx:1-42](), [thinc/layers/sparselinear.pyx:1-216](), [thinc/layers/premap_ids.pyx:1-81]()

---

