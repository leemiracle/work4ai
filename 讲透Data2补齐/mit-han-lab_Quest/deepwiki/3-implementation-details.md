<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/Quest · page 3 Implementation Details · fetched 2026-11-22 -->

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation/llama.py](evaluation/llama.py)
- [evaluation/mistral.py](evaluation/mistral.py)
- [kernels/CMakeLists.txt](kernels/CMakeLists.txt)
- [kernels/include/decode/decode_page.cuh](kernels/include/decode/decode_page.cuh)
- [quest/ops/CMakeLists.txt](quest/ops/CMakeLists.txt)

</details>



This page provides a technical overview of Quest's core implementation components and their interactions. It documents the code architecture, custom CUDA kernels, and integration with existing model frameworks. For information about the query-aware sparsity algorithm itself, see [Query-Aware Sparsity](#2.1).

## Implementation Architecture

Quest is implemented as a set of interconnected components that work together to enable efficient long-context inference through query-aware sparsity.

```mermaid
graph TD
    QuestSystem["Quest System"] --> CoreComponents["Core Components"]
    QuestSystem --> Integration["Integration Layer"]
    QuestSystem --> CUDALayer["CUDA Layer"]
    
    subgraph "Core Components"
        QA["QuestAttention"]
        PKVT["paged_kv_t Structure"]
        LHHM["Local Heavy Hitter Mask"]
    end
    
    subgraph "Integration Layer"
        LlamaInt["Llama Integration"]
        MistralInt["Mistral Integration"]
        PatchFn["enable_quest_attention_eval()"]
    end
    
    subgraph "CUDA Layer"
        AppendKVCache["AppendPagedKVCache Kernels"]
        QKRotary["QKApplyRotary Kernels"]
        Extension["PyTorch Extension"]
    end
    
    QA --> LHHM
    QA --> PKVT
    QA --> PatchFn
    PKVT --> AppendKVCache
    PatchFn --> LlamaInt
    PatchFn --> MistralInt
    AppendKVCache --> Extension
    QKRotary --> Extension
```

Sources: [evaluation/quest_attention.py:1-267](), [kernels/include/decode/decode_page.cuh:16-732](), [quest/ops/CMakeLists.txt:1-45]()

## Quest Attention Implementation

The core of Quest is the modified attention mechanism implemented in `QuestAttention` which selectively processes only the most relevant tokens from the context.

### Local Heavy Hitter Mask

The `local_heavy_hitter_mask` function determines which tokens contribute most significantly to the attention output:

```mermaid
flowchart TD
    attn_weights["Attention Weights<br>[BS, head, query, keys]"] --> chunk["Chunk Attention Weights"]
    chunk --> topk["Find Top-k Important Chunks"]
    topk --> expandChunks["Expand Chunks to Original Size"]
    expandChunks --> mask["Boolean Mask of Important Tokens"]
    
    subgraph "Implementation in local_heavy_hitter_mask"
        chunk1["Pad to Divisible by chunk_size"]
        chunk2["Reshape to [BS, head, query, keys/chunk_size, chunk_size]"]
        chunk3["Take Maximum Within Each Chunk (amax)"]
        topk1["Select Top-k Chunks with Highest Max Value"]
        topk2["Convert Indices to Original Token Positions"]
        mask1["Create Boolean Mask with scatter_()"]
        mask2["Remove Padding to Get Final Mask"]
        
        chunk1 --> chunk2 --> chunk3
        chunk3 --> topk1 --> topk2
        topk2 --> mask1 --> mask2
    end
```

Sources: [evaluation/quest_attention.py:23-69]()

### Modified Attention Forward Pass

The forward method modifies the standard attention mechanism to use sparse attention:

```mermaid
flowchart TD
    hidden["Hidden States"] --> query["Query States"]
    hidden --> key["Key States"]
    hidden --> value["Value States"]
    
    query --> rotary["Apply Rotary Embeddings"]
    key --> rotary
    
    rotary --> matmul["Compute attn_weights = Q·K^T"]
    matmul --> sign["Calculate Max Key Values<br>(for each query)"]
    sign --> quantize["Compute quantized_weight<br>(Estimation of token importance)"]
    
    quantize --> heavyHitter["local_heavy_hitter_mask()"]
    heavyHitter --> mask["Create Sparse Attention Mask"]
    
    mask --> apply["Apply Mask to Attention Weights"]
    apply --> softmax["Softmax on Remaining Values"]
    
    softmax --> output["Compute Attention Output<br>(Only with Important Tokens)"]
    value --> output
    
    output --> projectOut["Project Output<br>(o_proj)"]
```

Sources: [evaluation/quest_attention.py:72-240]()

### Model Patching

Quest integrates with existing models by patching the attention mechanism at runtime:

```mermaid
flowchart LR
    model["LLM Model"] --> enable["enable_quest_attention_eval()"]
    enable --> findAttention["Find Attention Modules"]
    findAttention --> patch["Patch with Quest Attention"]
    
    subgraph "Patching Process"
        patch1["Store Original Forward as flash_forward"]
        patch2["Replace forward() with Quest Implementation"]
        patch3["Set token_budget and chunk_size Parameters"]
        
        patch1 --> patch2 --> patch3
    end
```

Sources: [evaluation/quest_attention.py:247-266](), [evaluation/llama.py:493-505](), [evaluation/mistral.py:491-503]()

## Paged KV Cache Implementation

Quest implements a paged key-value cache system to efficiently manage memory for large context windows.

### paged_kv_t Structure

The core data structure is `paged_kv_t`, which organizes the KV cache into pages:

```mermaid
classDiagram
    class paged_kv_t {
        +uint32_t num_heads
        +uint32_t page_size
        +uint32_t head_dim
        +uint32_t batch_size
        +uint32_t page_budget
        +uint32_t last_page_len
        +IdType last_page_idx
        +DType* data
        +IdType* indices
        +DType** ptrs
        +IdType* indptr
        +get_k_elem_offset()
        +get_v_elem_offset()
        +get_k_ptr()
        +get_v_ptr()
    }
```

The structure includes:
- Metadata: `num_heads`, `page_size`, `head_dim`, `batch_size`, `page_budget`
- Memory pointers: `data` (raw data), `indices` (page indices), `indptr` (batch boundaries)
- Access methods: `get_k_elem_offset()`, `get_v_elem_offset()`, `get_k_ptr()`, `get_v_ptr()`

Sources: [kernels/include/decode/decode_page.cuh:79-352]()

### Page Management

Quest implements two key operations for page management:

1. **AppendPagedKVCacheDecode**: Adds a single new token to the KV cache during decoding
2. **AppendPagedKVCachePrefill**: Adds multiple tokens during the prefill phase

```mermaid
flowchart TD
    append["AppendPagedKVCache"] --> ifDecode{"Decode or Prefill?"}
    
    ifDecode -->|"Decode<br>(Single Token)"| decode["AppendPagedKVCacheDecodeKernel"]
    ifDecode -->|"Prefill<br>(Multiple Tokens)"| prefill["AppendPagedKVCachePrefillKernel"]
    
    decode --> updateCache["Update KV Cache"]
    prefill --> updateCache
    
    updateCache --> calculateMeta["Update Metadata for<br>Page Selection"]
```

Sources: [kernels/include/decode/decode_page.cuh:392-642]()

## CUDA Kernels

Quest uses custom CUDA kernels to implement core functionality efficiently.

### Key Kernels

The system includes several specialized CUDA kernels:

| Kernel | Purpose |
|--------|---------|
| `AppendPagedKVCacheDecodeKernel` | Appends a single token to the paged KV cache |
| `AppendPagedKVCachePrefillKernel` | Appends multiple tokens to the paged KV cache |
| `QKApplyRotaryInPlaceKernel` | Applies rotary position embeddings |

```mermaid
flowchart LR
    PyTorch["PyTorch API"] --> Extension["PyTorch C++ Extension"]
    Extension --> CUDA["CUDA Kernels"]
    
    subgraph "CUDA Implementation"
        AppendDecode["AppendPagedKVCacheDecodeKernel"]
        AppendPrefill["AppendPagedKVCachePrefillKernel"]
        QKApplyRotary["QKApplyRotaryInPlaceKernel"]
    end
    
    CUDA --> AppendDecode
    CUDA --> AppendPrefill
    CUDA --> QKApplyRotary
    
    AppendDecode --> DataManagement["Key-Value Cache Management"]
    AppendPrefill --> DataManagement
    QKApplyRotary --> PositionalEncoding["Position Encoding"]
```

Sources: [kernels/include/decode/decode_page.cuh:392-728]()

### Vectorized Operations

The kernels utilize vectorized operations for efficiency:

```mermaid
flowchart TD
    input["Input Data"] --> vectorize["Vectorize to vec_t<DType, vec_size>"]
    vectorize --> process["Process Data in Vectors"]
    process --> store["Store Results"]
    
    subgraph "Vector Operations"
        load["cast_load()"]
        compute["Vector Math Operations"]
        reduction["vec_reduct() for Min/Max"]
        store_op["cast_store()"]
        
        load --> compute --> reduction --> store_op
    end
```

Sources: [kernels/include/decode/decode_page.cuh:353-378]()

## PyTorch Extension

Quest exposes its CUDA functionality to Python through a PyTorch extension.

### Build Configuration

The extension is built using CMake with the following dependencies:

- PyTorch
- CUDA
- pybind11
- FlashInfer (for some algorithms)
- RAFT (for CUDA utilities)

```mermaid
flowchart TD
    CMake["CMakeLists.txt"] --> FindDeps["Find Dependencies"]
    FindDeps --> CompileOps["Compile CUDA Operations"]
    CompileOps --> BuildExt["Build PyTorch Extension"]
    
    subgraph "Dependencies"
        PyTorch["PyTorch"]
        CUDA["CUDA Toolkit"]
        Pybind["pybind11"]
        FlashInfer["FlashInfer"]
        RAFT["RAPIDS RAFT"]
    end
    
    FindDeps --> PyTorch
    FindDeps --> CUDA
    FindDeps --> Pybind
    FindDeps --> FlashInfer
    FindDeps --> RAFT
```

Sources: [quest/ops/CMakeLists.txt:1-45](), [kernels/CMakeLists.txt:1-100]()

## Model Integration

Quest integrates with both Llama and Mistral models through runtime patching of the attention mechanisms.

### Integration Process

```mermaid
flowchart TD
    HF["HuggingFace Transformers"] --> LlamaModel["LlamaModel"]
    HF --> MistralModel["MistralModel"]
    
    LlamaModel --> LlamaAttention["LlamaAttention"]
    MistralModel --> MistralAttention["MistralAttention"]
    
    LlamaAttention --> enable["enable_tuple_kv_cache_for_llama()"]
    MistralAttention --> enableMistral["enable_tuple_kv_cache_for_mistral()"]
    
    enable --> PatchLlama["Patch Llama with Quest Attention"]
    enableMistral --> PatchMistral["Patch Mistral with Quest Attention"]
    
    PatchLlama --> QuestAttention["QuestAttention Implementation"]
    PatchMistral --> QuestAttention
    
    QuestAttention --> LHHM["local_heavy_hitter_mask()"]
    QuestAttention --> KVCache["Paged KV Cache"]
```

Sources: [evaluation/llama.py:493-505](), [evaluation/mistral.py:491-503]()

### Attention Patching Details

The patching process includes the following steps:

1. Store the original attention forward method as `flash_forward`
2. Replace the `forward` method with Quest's implementation
3. Set the `token_budget` and `chunk_size` parameters for controlling sparsity
4. Add a `layer_id` attribute to help the implementation identify which layers to apply sparsity to

For compatibility with different key-value cache formats, Quest can enable tuple KV cache mode through `enable_tuple_kv_cache_for_llama()` and `enable_tuple_kv_cache_for_mistral()`.

Sources: [evaluation/quest_attention.py:247-266](), [evaluation/llama.py:493-505](), [evaluation/mistral.py:491-503]()

## Implementation Workflow

The following diagram shows the complete workflow of the Quest implementation:

```mermaid
flowchart TD
    ModelLoad["Load Pretrained Model"] --> Patch["Patch with enable_quest_attention_eval()"]
    
    Patch --> InputProcess["Process Input Tokens"]
    InputProcess --> Forward["Model Forward Pass"]
    
    Forward --> QuestAttention["QuestAttention.forward()"]
    QuestAttention --> QueryProj["Compute Query Projection"]
    QueryProj --> KeyValueProj["Compute Key/Value Projection"]
    
    KeyValueProj --> PositionEmbed["Apply Rotary Embeddings"]
    PositionEmbed --> UpdateKVCache["Update Paged KV Cache"]
    
    UpdateKVCache --> ComputeAttention["Compute Initial Attention Weights"]
    ComputeAttention --> EstimateImportance["Estimate Token Importance"]
    EstimateImportance --> SelectTokens["Select Important Tokens (local_heavy_hitter_mask)"]
    
    SelectTokens --> MaskAttention["Apply Mask to Attention Weights"]
    MaskAttention --> Softmax["Apply Softmax to Masked Weights"]
    Softmax --> AttentionOutput["Compute Sparse Attention Output"]
    
    AttentionOutput --> Project["Project Output (o_proj)"]
    Project --> Output["Return Output"]
```

Sources: [evaluation/quest_attention.py:72-240]()

---

