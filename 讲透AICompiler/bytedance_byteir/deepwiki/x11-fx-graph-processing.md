<!-- source: DeepWiki mcp.deepwiki.com · repo bytedance/byteir · extra page FX Graph Processing · fetched 2026-11-17 -->

# FX Graph Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontends/torch-frontend/scripts/build_and_test.sh](frontends/torch-frontend/scripts/build_and_test.sh)
- [frontends/torch-frontend/scripts/envsetup.sh](frontends/torch-frontend/scripts/envsetup.sh)
- [frontends/torch-frontend/third_party/patches/fx_importer.patch](frontends/torch-frontend/third_party/patches/fx_importer.patch)
- [frontends/torch-frontend/torch-cpu-requirements.txt](frontends/torch-frontend/torch-cpu-requirements.txt)
- [frontends/torch-frontend/torch-cuda-requirements.txt](frontends/torch-frontend/torch-cuda-requirements.txt)
- [frontends/torch-frontend/torch-frontend/python/CMakeLists.txt](frontends/torch-frontend/torch-frontend/python/CMakeLists.txt)
- [frontends/torch-frontend/torch-frontend/python/setup.py](frontends/torch-frontend/torch-frontend/python/setup.py)
- [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py](frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py)
- [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/utils.py](frontends/torch-frontend/torch-frontend/python/test/test_fximporter/utils.py)
- [frontends/torch-frontend/torch-frontend/python/test/test_utils/test_jit_transforms.py](frontends/torch-frontend/torch-frontend/python/test/test_utils/test_jit_transforms.py)
- [frontends/torch-frontend/torch-frontend/python/torch_frontend/__init__.py](frontends/torch-frontend/torch-frontend/python/torch_frontend/__init__.py)
- [frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_rewrite.py](frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_rewrite.py)
- [frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_utils.py](frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_utils.py)
- [frontends/torch-frontend/torch-frontend/python/torch_frontend/tools/compiler.py](frontends/torch-frontend/torch-frontend/python/torch_frontend/tools/compiler.py)
- [frontends/torch-frontend/torch-frontend/python/torch_frontend/utils/__init__.py](frontends/torch-frontend/torch-frontend/python/torch_frontend/utils/__init__.py)
- [frontends/torch-frontend/torch-frontend/python/torch_frontend/utils/jit_transforms.py](frontends/torch-frontend/torch-frontend/python/torch_frontend/utils/jit_transforms.py)
- [runtime/python/examples/distribute_mlp.py](runtime/python/examples/distribute_mlp.py)

</details>



This page documents the FX graph preprocessing, pattern rewriting, and FX importer customizations used in the ByteIR PyTorch frontend. FX (Functional Transforms) graphs are PyTorch's intermediate representation produced by `torch.export` or `torch.compile`. Before converting these graphs to MLIR, ByteIR applies several preprocessing transformations to canonicalize operations, optimize patterns, and handle special cases.

For information about the overall PyTorch compilation pipeline, see [Compilation Pipeline](#3.1.1). For distributed collective operations handling, see [Distributed Operations](#3.1.3). For Flash Attention integration, see [Flash Attention Integration](#3.1.4).

## Overview

FX graph processing in ByteIR consists of three main components:

1. **Graph Preprocessing** - Canonicalization and normalization of FX graph structures
2. **Pattern Rewriting** - Recognition and replacement of specific computational patterns (especially attention mechanisms)
3. **FX Importer Patching** - Modifications to torch-mlir's FX importer to support distributed operations and special tensor types

The entry points for these operations are exposed in the `torch_frontend` module:

```python
from torch_frontend import preprocess_fx_graph, fx_replace_attn_pattern
```

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/__init__.py:6-8]()

## Graph Preprocessing Pipeline

The `preprocess_fx_graph()` function applies a series of transformations to normalize FX graphs before MLIR conversion. This function is the main entry point for FX graph preprocessing.

### Preprocessing Flow

```mermaid
graph TB
    Input["Input FX GraphModule"]
    Check["Check if graph returns nothing"]
    Empty["Return unchanged"]
    
    Replace1["Replace squeeze.dims → prims.squeeze"]
    Replace2["Replace _unsafe_index_put → index_put_.hacked_twin"]
    Unwrap["Unwrap single-element tuple returns"]
    ListToTuple["Convert list returns → tuple returns"]
    RemoveNones["Remove None values from outputs"]
    StripOverloads["Strip operation overloads"]
    Replace3["Replace threshold_backward pattern"]
    ReplaceFull["Replace aten.full boolean arguments"]
    
    Output["Preprocessed FX GraphModule"]
    
    Input --> Check
    Check -->|"returns nothing"| Empty
    Check -->|"has outputs"| Replace1
    Replace1 --> Replace2
    Replace2 --> Unwrap
    Unwrap --> ListToTuple
    ListToTuple --> RemoveNones
    RemoveNones --> StripOverloads
    StripOverloads --> Replace3
    Replace3 --> ReplaceFull
    ReplaceFull --> Output
    Empty --> Output
```

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_utils.py:159-172]()

### Key Transformations

The preprocessing pipeline performs the following transformations:

| Transformation | Purpose | Implementation |
|----------------|---------|----------------|
| `squeeze.dims` → `prims.squeeze` | Normalize squeeze operations | `squeeze_dims_pattern` / `squeeze_dims_replacement` |
| `_unsafe_index_put` → `index_put_.hacked_twin` | Handle unsafe index operations | `unsafe_index_put_pattern` / `unsafe_index_put_replacement` |
| Unwrap single tuples | Simplify return structures | `_unwrap_single_tuple_return()` |
| List → Tuple conversion | Standardize return types | `_list_return_to_tuple_return()` |
| Remove None outputs | Clean up unused outputs | `_remove_nones()` |
| Strip overloads | Simplify operation signatures | `strip_overloads()` |
| `threshold_backward` replacement | Replace with `torch.where` pattern | `threshold_backward_pattern` / `threshold_backward_replacement` |
| Boolean `aten.full` arguments | Convert `True`/`False` to `1`/`0` | `_replace_aten_full_arugment()` |

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_utils.py:107-172]()

### Return Value Handling

The preprocessing pipeline handles several return value edge cases:

#### Empty Returns

```mermaid
graph LR
    Check["_returns_nothing()"]
    Input["FX Graph"]
    Return["Return unchanged"]
    
    Input --> Check
    Check -->|"output node has empty tuple"| Return
```

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_utils.py:5-12]()

#### Single-Element Tuple Unwrapping

```mermaid
graph LR
    Before["return (tensor,)"]
    After["return tensor"]
    
    Before -->|"_unwrap_single_tuple_return()"| After
```

The function searches for output nodes with single-element tuples and unwraps them to simplify the return structure.

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_utils.py:15-34]()

#### None Removal

```mermaid
graph LR
    Before["return (tensor1, None, tensor2)"]
    After["return (tensor1, tensor2)"]
    Indices["removed_indices = [1]"]
    
    Before -->|"_remove_nones()"| After
    Before -.->|"returns"| Indices
```

The function removes `None` values from output tuples and returns the indices of removed elements. This is important for maintaining consistency with expected output counts.

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_utils.py:54-77]()

### Operation Pattern Replacements

#### Boolean Arguments in aten.full

TorchScript doesn't support `torch.ops.aten.full([2, 1, 1, 128], True, dtype=torch.bool)`. The preprocessing replaces boolean literals with integers:

```python
# Before
torch.ops.aten.full([2, 1, 1, 128], True, dtype=torch.bool)

# After  
torch.ops.aten.full([2, 1, 1, 128], 1, dtype=torch.bool)
```

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_utils.py:79-104]()

#### Threshold Backward Replacement

The `threshold_backward` pattern is replaced with an equivalent `torch.where` implementation:

```python
# Pattern
torch.ops.aten.threshold_backward(grad_output, inp, threshold)

# Replacement
true_branch = torch.zeros_like(grad_output)
cond = torch.le(inp, threshold)
torch.where(cond, true_branch, grad_output)
```

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_utils.py:107-113]()

### Decomposed Operations

The `list_decomposed_ops()` function returns a list of operations that are expected to be decomposed during FX graph processing:

```python
[
    torch.ops.aten.embedding_dense_backward,
    torch.ops.aten._native_batch_norm_legit_functional,
    torch.ops.aten.native_batch_norm_backward,
    torch.ops.aten.native_dropout_backward,
    torch.ops.aten.native_layer_norm_backward,
    torch.ops.aten.select_backward,
    torch.ops.aten.slice_backward,
    torch.ops.aten.split_with_sizes,
    torch.ops.aten.tril,
    torch.ops.aten.triu
]
```

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_utils.py:144-156]()

## Pattern Rewriting for Attention

The `fx_replace_attn_pattern()` function recognizes and replaces various attention patterns with optimized implementations, primarily using PyTorch's `scaled_dot_product_attention` operation.

### Supported Attention Patterns

```mermaid
graph TB
    Input["FX GraphModule with Attention"]
    Canon["canonicalize_graph_before_replacement()"]
    
    P1["GPT2 Attention Pattern<br/>AttnPattern → AttnReplacement"]
    P2["NanoGPT Attention Pattern<br/>AttnPattern1 → AttnReplacement1"]
    P3["LLaMA Attention Pattern<br/>AttnPattern2 → AttnReplacement2"]
    P4["Bloom Attention Pattern<br/>AttnPattern3 → AttnReplacement3"]
    P5["OPT Attention Pattern<br/>AttnPattern4 → AttnReplacement4"]
    P6["LLaMA-2 Attention Pattern<br/>AttnPattern5 → AttnReplacement5"]
    P7["LLaMA aten Pattern<br/>LLaMAAttnPattern → LLaMAAttnReplacement"]
    
    Output["Optimized FX GraphModule"]
    
    Input --> Canon
    Canon --> P1
    P1 --> P2
    P2 --> P3
    P3 --> P4
    P4 --> P5
    P5 --> P6
    P6 --> P7
    P7 --> Output
```

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_rewrite.py:282-292]()

### Canonicalization Before Pattern Matching

Before pattern matching, the `canonicalize_graph_before_replacement()` function normalizes the graph:

1. **Dropout Module Conversion**: Converts `call_module` operations for `torch.nn.Dropout` to `call_function` operations using `torch.nn.functional.dropout`
2. **Softmax Argument Canonicalization**: Ensures `softmax` calls have standardized keyword arguments (`dim`, `_stacklevel`, `dtype`)
3. **Dropout Argument Canonicalization**: Ensures `dropout` calls have standardized keyword arguments (`p`, `training`, `inplace`)

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_rewrite.py:227-266]()

### Example Pattern: GPT2 Attention

The GPT2 attention pattern consists of:
1. Query-Key matrix multiplication
2. Scaling division
3. Causal mask application
4. Softmax
5. Dropout
6. Attention-Value multiplication

```mermaid
graph TB
    Q["query"]
    K["key"]
    V["value"]
    
    QK["matmul(Q, K.T)"]
    Scale["QK / inv_scale"]
    Mask["where(causal_mask, scaled, mask_value)"]
    Soft["softmax(masked, dim=-1)"]
    Drop["dropout(soft, p)"]
    Out["matmul(dropped, V)"]
    
    Q --> QK
    K --> QK
    QK --> Scale
    Scale --> Mask
    Mask --> Soft
    Soft --> Drop
    Drop --> Out
    V --> Out
```

This pattern is replaced with:

```python
torch.ops.aten.scaled_dot_product_attention(
    q, k, v,
    attn_mask=None,
    dropout_p=dropout_p,
    is_causal=True,
    scale=1.0 / inv_scale
)
```

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_rewrite.py:13-36]()

### LLaMA Attention Pattern with Flash Attention

The LLaMA aten pattern is more complex and involves explicit expand, view, and bmm operations. This pattern is replaced with ByteIR's custom Flash Attention implementation:

```python
# Pattern involves multiple aten operations:
# transpose, expand, clone, _unsafe_view, bmm, div, add, maximum, _softmax, etc.

# Replacement uses Flash Attention v2
query = query.transpose(1, 2)
key = key.transpose(1, 2) 
value = value.transpose(1, 2)

out, q_pad, k_pad, v_pad, out_pad, softmax_lse, S_dmask, rng_state = \
    torch.ops.byteir.flash_attn_fwd(
        query, key, value,
        dropout_p=0.0,
        softmax_scale=1.0/inv_scale,
        is_causal=True,
        return_softmax=False
    )

out = out.transpose(1, 2)
```

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_rewrite.py:183-224]()

## FX Importer Patches

ByteIR applies patches to torch-mlir's FX importer to support additional features. These patches are located in `frontends/torch-frontend/third_party/patches/` and are applied during the build process.

### Patch Application Process

```mermaid
graph LR
    Clone["Clone torch-mlir submodule"]
    Clean["git clean -fd"]
    Apply["Apply patches from ../patches/*"]
    
    Clone --> Clean
    Clean --> Apply
```

**Sources:** [frontends/torch-frontend/scripts/envsetup.sh:23-30]()

### Key Modifications to FX Importer

The `fx_importer.patch` file makes several critical modifications to torch-mlir's FX importer:

#### 1. Distributed Collective Operations Support

Adds support for `AsyncCollectiveTensor` and distributed functional collectives:

```python
from torch.distributed._functional_collectives import (
    AsyncCollectiveTensor as TorchAsyncCollectiveTensor
)
```

This enables the importer to handle PyTorch's distributed collective operations from `torch.distributed._functional_collectives`.

**Sources:** [frontends/torch-frontend/third_party/patches/fx_importer.patch:9-11]()

#### 2. OpOverloadPacket Handling

Adds support for `OpOverloadPacket` which allows dispatching to aten ops when the exact overload is stored in node metadata:

```python
# ref: https://github.com/pytorch/pytorch/blob/main/torch/_ops.py#L1015
elif isinstance(target, torch._ops.OpOverloadPacket):
    # Retrieval OpOverload from node.meta and dispatch a aten op
    assert "original_aten" in node.meta and node.meta["original_aten"] is not None
    self._import_torch_op_overload(loc, node, node.meta["original_aten"])
```

**Sources:** [frontends/torch-frontend/third_party/patches/fx_importer.patch:20-24]()

#### 3. C10D Functional Operations Import

Adds a specialized import method `_import_torch_c10d_functional_op_overload()` that handles distributed collective operations. This method:

1. Resolves process group information from group names
2. Extracts group rank, size, and global ranks
3. Transforms the operation signature to include this metadata

```mermaid
graph TB
    Node["FX Node with c10d op"]
    Resolve["resolve_group_name(group_name)"]
    Extract["Extract rank, size, global_ranks"]
    ImportArgs["Import arguments with group metadata"]
    CreateOp["Create MLIR operation"]
    
    Node --> Resolve
    Resolve --> Extract
    Extract --> ImportArgs
    ImportArgs --> CreateOp
```

The key functionality includes resolving group names to process group information:

```python
def resolve_group_name(group_name: str) -> Tuple[str, List[int], int]:
    group = torch._C._distributed_c10d._resolve_process_group(group_name)
    group_rank = group.rank()
    group_size = group.size()
    global_group_ranks = c10d.get_process_group_ranks(group)
    return group_name, global_group_ranks, group_size
```

**Sources:** [frontends/torch-frontend/third_party/patches/fx_importer.patch:32-86](), [frontends/torch-frontend/third_party/patches/fx_importer.patch:104-108]()

#### 4. AsyncCollectiveTensor Unwrapping

Handles unwrapping of `AsyncCollectiveTensor` when creating vtensor literals:

```python
# unwrap from TorchAsyncCollectiveTensor
tensor = tensor.elem if isinstance(tensor, TorchAsyncCollectiveTensor) else tensor
```

**Sources:** [frontends/torch-frontend/third_party/patches/fx_importer.patch:141-142]()

#### 5. FakeTensor Handling

Adds support for exporting models under fake mode by generating random tensors for `FakeTensor` parameters:

```python
# NOTE: if we torch.export a torch.nn.Module under fake mode, 
# the parameters in the fx.GraphModule will be FakeTensor.
# So we specifically handle FakeTensor here by randomly generating 
# a tensor of the same shape and dtype.
if isinstance(tensor, TorchFakeTensor):
    np_tensor = np.random.rand(*list(tensor.shape)).astype(npy_dtype)
else:
    np_tensor = np.array(tensor.tolist()).astype(npy_dtype)
```

**Sources:** [frontends/torch-frontend/third_party/patches/fx_importer.patch:152-158]()

#### 6. DenseResourceElementsAttr Optimization

Modifies vtensor literal creation to always use splat `DenseElementsAttr` instead of `DenseResourceElementsAttr` for better optimization:

```python
# One element constants are more optimizable as splat DenseElementsAttr
if True:  # Changed from: if np_tensor.size == 1:
    try:
        dtype = tensor.dtype
        element_type = TORCH_DTYPE_TO_MLIR_TYPE[dtype]()
        # ... create splat attribute
```

**Sources:** [frontends/torch-frontend/third_party/patches/fx_importer.patch:162]()

#### 7. Unregistered Operation Handling

Improves handling of operations not registered in MLIR by stripping the `torch.` prefix:

```python
if not context.is_registered_operation(mlir_op_name):
    mlir_op_name_ = mlir_op_name[6:] if mlir_op_name.startswith("torch.") else mlir_op_name
    operation = Operation.create(
        "torch.operator",
        attributes={"name": StringAttr.get(mlir_op_name_)},
        # ...
    )
```

**Sources:** [frontends/torch-frontend/third_party/patches/fx_importer.patch:170-174]()

### CCL Operations Integration

The patched importer enables compilation of distributed models with collective operations. Example test case:

```mermaid
graph TB
    Model["torch.nn.Module with funcol ops"]
    Export["torch.export.export(module, inputs)"]
    Compile["compile_dynamo_model(prog, 'stablehlo')"]
    MLIR["StableHLO MLIR with ccl.* ops"]
    
    Model --> Export
    Export --> Compile
    Compile --> MLIR
    
    Example1["funcol.all_reduce → ccl.all_reduce"]
    Example2["funcol.all_gather_tensor → ccl.all_gather"]
    Example3["funcol.reduce_scatter_tensor → ccl.reduce_scatter"]
    Example4["funcol.broadcast → ccl.broadcast"]
    
    MLIR -.-> Example1
    MLIR -.-> Example2
    MLIR -.-> Example3
    MLIR -.-> Example4
```

**Sources:** [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:14-102]()

## Integration with Compilation Pipeline

The FX graph processing components integrate into the overall compilation pipeline as follows:

```mermaid
graph TB
    Input["torch.nn.Module"]
    Export["torch.export() / torch.compile()"]
    FXGraph["FX GraphModule"]
    
    Preprocess["preprocess_fx_graph()"]
    Rewrite["fx_replace_attn_pattern()"]
    
    Importer["Patched FX Importer"]
    TorchMLIR["Torch Dialect MLIR"]
    StableHLO["StableHLO MLIR"]
    
    Input --> Export
    Export --> FXGraph
    FXGraph --> Preprocess
    Preprocess --> Rewrite
    Rewrite --> Importer
    Importer --> TorchMLIR
    TorchMLIR --> StableHLO
```

The preprocessing and rewriting steps occur before the FX graph is imported to MLIR. The patched FX importer then handles the conversion to Torch dialect, which is subsequently lowered to StableHLO.

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/__init__.py:1-10]()

## Utility Functions

### get_none_indices()

Returns indices of `None` values in the output tuple without modifying the graph:

```python
none_indices = get_none_indices(fx_graph)
# Returns: [1, 3] if output is (tensor, None, tensor, None, tensor)
```

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_utils.py:128-141]()

### HFTracer

A specialized tracer for HuggingFace models that can properly trace operations like `torch.full`:

```python
from torch_frontend.fx_rewrite import hf_symbolic_trace

gm = hf_symbolic_trace(root_module, concrete_args)
```

**Sources:** [frontends/torch-frontend/torch-frontend/python/torch_frontend/fx_rewrite.py:269-280]()

## Testing

The FX graph processing functionality is tested through several test suites:

| Test File | Purpose |
|-----------|---------|
| `test/test_fximporter/test_ccl.py` | Tests distributed collective operations import |
| `test/test_utils/test_jit_transforms.py` | Tests JIT graph transformations (not directly FX but related) |

**Sources:** [frontends/torch-frontend/torch-frontend/python/test/test_fximporter/test_ccl.py:1-139](), [frontends/torch-frontend/torch-frontend/python/test/test_utils/test_jit_transforms.py:1-137]()

---

