<!-- source: DeepWiki mcp.deepwiki.com · repo apache/tvm · extra page Memory Planning and Allocation · fetched 2026-11-19 -->

# Memory Planning and Allocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/get_started/tutorials/ir_module.py](docs/get_started/tutorials/ir_module.py)
- [docs/how_to/tutorials/customize_opt.py](docs/how_to/tutorials/customize_opt.py)
- [docs/how_to/tutorials/e2e_opt_model.py](docs/how_to/tutorials/e2e_opt_model.py)
- [docs/tirx/api/cuda_compile.rst](docs/tirx/api/cuda_compile.rst)
- [docs/tirx/native_basics/cuda/compiling.rst](docs/tirx/native_basics/cuda/compiling.rst)
- [python/tvm/driver/build_module.py](python/tvm/driver/build_module.py)
- [python/tvm/relax/__init__.py](python/tvm/relax/__init__.py)
- [python/tvm/relax/op/builtin/builtin.py](python/tvm/relax/op/builtin/builtin.py)
- [python/tvm/relax/op/memory/memory.py](python/tvm/relax/op/memory/memory.py)
- [python/tvm/relax/op/vm/vm.py](python/tvm/relax/op/vm/vm.py)
- [python/tvm/relax/pipeline.py](python/tvm/relax/pipeline.py)
- [python/tvm/relax/vm_build.py](python/tvm/relax/vm_build.py)
- [src/relax/transform/call_tir_rewrite.cc](src/relax/transform/call_tir_rewrite.cc)
- [src/relax/transform/lower_alloc_tensor.cc](src/relax/transform/lower_alloc_tensor.cc)
- [src/relax/transform/rewrite_cuda_graph.cc](src/relax/transform/rewrite_cuda_graph.cc)
- [src/relax/transform/static_plan_block_memory.cc](src/relax/transform/static_plan_block_memory.cc)
- [tests/python/disco/test_nvshmem.py](tests/python/disco/test_nvshmem.py)
- [tests/python/relax/test_transform_rewrite_cuda_graph.py](tests/python/relax/test_transform_rewrite_cuda_graph.py)
- [tests/python/relax/test_transform_static_plan_block_memory.py](tests/python/relax/test_transform_static_plan_block_memory.py)

</details>



## Purpose and Scope
This document details the memory planning, tensor allocation, and execution graph rewriting infrastructure in Apache TVM's Relax IR. It covers the end-to-end memory pipeline spanning explicit tensor allocation (`CallTIRRewrite`), static storage reuse (`StaticPlanBlockMemory`), CUDA graph capturing (`RewriteCUDAGraph`), and lifetime management (`LowerAllocTensor` and `KillAfterLastUse`).

---

## 1. The Memory Planning Pipeline & Pass Ordering

Memory planning in Relax operates as a sequence of compiler transformations within the default build pipeline defined in `python/tvm/relax/pipeline.py:82-110` [python/tvm/relax/pipeline.py:82-110](). These passes transition high-level tensor operations into explicitly managed memory scopes and low-level runtime VM instructions.

```mermaid
graph TD
    sub0[""Input Relax IRModule""] --> pass1[""CallTIRRewrite (src/relax/transform/call_tir_rewrite.cc)""]
    pass1 --> pass2[""StaticPlanBlockMemory (src/relax/transform/static_plan_block_memory.cc)""]
    pass2 --> pass3[""RewriteCUDAGraph (src/relax/transform/rewrite_cuda_graph.cc)""]
    pass3 --> pass4[""LowerAllocTensor (src/relax/transform/lower_alloc_tensor.cc)""]
    pass4 --> pass5[""KillAfterLastUse""]
    pass5 --> out[""Lowered IRModule ready for VM Codegen""]
```
*Sources: `python/tvm/relax/pipeline.py`, `src/relax/transform/call_tir_rewrite.cc`, `src/relax/transform/static_plan_block_memory.cc`, `src/relax/transform/rewrite_cuda_graph.cc`*

---

## 2. Explicit Allocation with CallTIRRewrite

The `CallTIRRewrite` pass converts implicit output allocations in `call_tir`, `call_tir_inplace`, and `call_dps_packed` primitives into explicit `relax.builtin.alloc_tensor` calls followed by `call_tir_packed` invocations [src/relax/transform/call_tir_rewrite.cc:20-48]().

### Key Implementation: `CallTIRMutator`
The C++ class `CallTIRMutator` (`src/relax/transform/call_tir_rewrite.cc:49`) traverses Relax functions in post-order, inspecting `CallObj` nodes:
- For single-tensor outputs, it emits a `relax.builtin.alloc_tensor` using `AllocateOutputTensor` [src/relax/transform/call_tir_rewrite.cc:80-84]().
- For tuple outputs, it flattens and allocates individual output tensors [src/relax/transform/call_tir_rewrite.cc:93-121]().
- It rewrites the invocation into a `call_tir_packed` referencing the allocated buffer [src/relax/transform/call_tir_rewrite.cc:141-158]().

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Concept"]
        A["Explicit Tensor Allocation Rewrite"]
    end
    subgraph CodeSpace["Code Entity Space"]
        B["tvm::relax::CallTIRMutator"] --> C["src/relax/transform/call_tir_rewrite.cc"]
        C --> D["relax.builtin.alloc_tensor"]
        C --> E["relax.call_tir_packed"]
    end
    NaturalLanguage --> CodeSpace
```
*Sources: `src/relax/transform/call_tir_rewrite.cc`*

---

## 3. Static Memory Planning: StaticPlanBlockMemory

`StaticPlanBlockMemory` (`src/relax/transform/static_plan_block_memory.cc:20`) performs static analysis and reuse planning at the `BindingBlock` level. It eliminates redundant allocations by sharing memory buffers among tensors with non-overlapping lifetimes.

### Core Data Structure: `StorageTokenObj`
Reusable memory blocks are represented by `StorageTokenObj` (`src/relax/transform/static_plan_block_memory.cc:105`), which tracks:
- `ref_counter`: Reference count across usage sites [src/relax/transform/static_plan_block_memory.cc:110].
- `bytes`: Symbolic or constant size expression (`PrimExpr`) [src/relax/transform/static_plan_block_memory.cc:113].
- `dtype`: Data type (`DLDataType`) [src/relax/transform/static_plan_block_memory.cc:115].
- `storage_scope`: Memory scope (e.g., `global`) [src/relax/transform/static_plan_block_memory.cc:117].

### Three Stages of Planning
1. **Initialization**: Creates a `StorageToken` for each `alloc_tensor` that qualifies for memory sharing [src/relax/transform/static_plan_block_memory.cc:28-31] (excluding function parameters, return values, cross-block tensors, or conditional expressions).
2. **Allocation Planning**: Maintains a pool of available storage tokens. Checks if an existing token can satisfy a new allocation request under sizing criteria; otherwise, allocates a new storage block [src/relax/transform/static_plan_block_memory.cc:33-38].
3. **IR Rewrite**: Inserts `memory.alloc_storage` at the first usage site of each storage token and replaces `builtin.alloc_tensor` with `memory.alloc_tensor` [src/relax/transform/static_plan_block_memory.cc:41-48].

### Dynamic Shape Support via Upper Bounds
Dynamic shapes are supported via the `tir_var_upper_bound` function attribute [src/relax/transform/static_plan_block_memory.cc:55-66]. For example:
```python
R.func_attr({"tir_var_upper_bound": {"n": 1024}})
```
This specifies the upper bound for TIR variable `n`, allowing the pass to statically compute maximum buffer requirements [src/relax/transform/static_plan_block_memory.cc:55-66].

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["Static Memory Planning Pass"]
    end
    subgraph CodeSpace["Code Entity Space"]
        B["tvm::relax::StorageTokenObj"] --> C["src/relax/transform/static_plan_block_memory.cc"]
        D["tvm::relax::StorageToken"] --> C
        E["R.memory.alloc_storage"] --> F["python/tvm/relax/op/vm/vm.py"]
        G["R.memory.alloc_tensor"] --> F
    end
    NaturalLanguage --> CodeSpace
```
*Sources: `src/relax/transform/static_plan_block_memory.cc`, `python/tvm/relax/op/vm/vm.py`*

---

## 4. CUDA Graph Rewriting and Capture

The `RewriteCUDAGraph` pass (`src/relax/transform/rewrite_cuda_graph.cc:21`) captures sequences of static CUDA kernel launches into executable CUDA graphs to reduce launch overhead.

### Planning and Lifting (`CUDAGraphRewritePlanner`)
- **Static Regions**: Identified as subgraphs depending strictly on internally allocated storage (`R.memory.alloc_storage`) with constant shapes and no control flow [src/relax/transform/rewrite_cuda_graph.cc:33-36].
- **Function Lifting**: `FuncBuilder` groups `alloc_storage` calls into a dedicated allocation function (e.g., `cuda_graph_alloc`) and lifts computational regions into separate capture functions (e.g., `main_cuda_graph_capture`) [src/relax/transform/rewrite_cuda_graph.cc:100-165, tests/python/relax/test_transform_rewrite_cuda_graph.py:97-120]().
- **Activation**: Enabled via PassContext configuration `relax.backend.use_cuda_graph` [src/relax/transform/rewrite_cuda_graph.cc:72-74, tests/python/relax/test_transform_rewrite_cuda_graph.py:31-36]().

*Sources: `src/relax/transform/rewrite_cuda_graph.cc`, `tests/python/relax/test_transform_rewrite_cuda_graph.py`*

---

## 5. Lowering and Lifetime Management: LowerAllocTensor and KillAfterLastUse

Following static planning and graph rewriting:
- **`LowerAllocTensor`**: Converts high-level memory primitives into concrete runtime operations.
- **`KillAfterLastUse`**: Inserts explicit `memory.kill_tensor` and `memory.kill_storage` instructions immediately following the last referenced use of each buffer [src/relax/transform/static_plan_block_memory.cc:49-54, tests/python/relax/test_transform_rewrite_cuda_graph.py:64-77](). This ensures prompt memory reclamation in the Relax Virtual Machine without requiring complex dynamic tracking.

*Sources: `src/relax/transform/static_plan_block_memory.cc`, `python/tvm/relax/pipeline.py`*

---

