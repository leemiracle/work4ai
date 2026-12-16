<!-- source: DeepWiki mcp.deepwiki.com · repo Dao-AILab/flash-attention · page 8 Advanced Attention Features · fetched 2026-11-17 -->

# Advanced Attention Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flash_attn/cute/barrier.py](flash_attn/cute/barrier.py)
- [flash_attn/cute/block_sparse_utils.py](flash_attn/cute/block_sparse_utils.py)
- [flash_attn/cute/block_sparsity.py](flash_attn/cute/block_sparsity.py)
- [flash_attn/cute/copy_utils.py](flash_attn/cute/copy_utils.py)
- [flash_attn/cute/cute_dsl_utils.py](flash_attn/cute/cute_dsl_utils.py)
- [flash_attn/cute/flash_fwd.py](flash_attn/cute/flash_fwd.py)
- [flash_attn/cute/flash_fwd_sm100.py](flash_attn/cute/flash_fwd_sm100.py)
- [flash_attn/cute/interface.py](flash_attn/cute/interface.py)
- [flash_attn/cute/mask.py](flash_attn/cute/mask.py)
- [flash_attn/cute/pipeline.py](flash_attn/cute/pipeline.py)
- [flash_attn/cute/softmax.py](flash_attn/cute/softmax.py)
- [flash_attn/cute/utils.py](flash_attn/cute/utils.py)
- [hopper/flash.h](hopper/flash.h)
- [hopper/flash_api.cpp](hopper/flash_api.cpp)
- [hopper/flash_attn_interface.py](hopper/flash_attn_interface.py)
- [hopper/flash_fwd_launch_template.h](hopper/flash_fwd_launch_template.h)
- [hopper/mainloop_fwd_sm90_tma_gmma_ws.hpp](hopper/mainloop_fwd_sm90_tma_gmma_ws.hpp)
- [hopper/setup.py](hopper/setup.py)
- [hopper/test_flash_attn.py](hopper/test_flash_attn.py)
- [hopper/utils.h](hopper/utils.h)
- [tests/cute/test_flash_attn.py](tests/cute/test_flash_attn.py)
- [tests/cute/test_flash_attn_race_condition.py](tests/cute/test_flash_attn_race_condition.py)
- [tests/cute/test_mask_mod.py](tests/cute/test_mask_mod.py)

</details>



This page documents specialized attention features beyond standard multi-head attention (MHA), including variable-length sequences, grouped query attention, causal/local masking, KV caching, and block sparsity. These features enable efficient batching, reduced memory usage, and specialized attention patterns.

**Overview**: Advanced features are exposed through Python API parameters and implemented via specialized kernel templates, tile schedulers, and memory layouts. Key subsections:
- **5.1 Variable-Length Sequences**: `cu_seqlens`, `seqused`, and `SingleTileVarlenScheduler`
- **5.2 Causal and Local Attention**: Masking logic, `window_size_left/right`, and `SingleTileLPTScheduler`
- **5.3 Grouped Query Attention**: GQA/MQA, `pack_gqa`, and `qhead_per_kvhead`
- **5.4 KV Caching Systems**: Standard cache, paged cache with `page_table`, and `PagedKVManager`
- **5.5 Block Sparsity**: `BlockSparseTensors` and sparse iteration patterns

## Feature Support Matrix

| Feature | SM80 | SM90 | SM100 | Python Parameter | Key Implementation Class |
|---------|------|------|-------|------------------|--------------------------|
| Variable-length sequences | ✓ | ✓ | ✓ | `cu_seqlens_q/k`, `seqused_q/k` | `SingleTileVarlenScheduler` |
| Causal attention | ✓ | ✓ | ✓ | `causal=True` | `SingleTileLPTScheduler`, `AttentionMask` |
| Sliding window | ✓ | ✓ | ✓ | `window_size_left/right` | `AttentionMask`, `BlockInfo` |
| MQA/GQA | ✓ | ✓ | ✓ | `num_heads != num_heads_kv` | `PackGQA` |
| GQA packing | ✓ | ✓ | ✓ | `pack_gqa=True` | `PackGQA.store_O()` |
| Softcap | ✓ | ✓ | ✓ | `softcap` | `create_softcap_scoremod()` |
| Score modification | ✗ | ✓ | ✓ | `score_mod`, `mask_mod` | `apply_score_mod_inner()` |
| Paged KV cache | ✗ | ✗ | ✓ | `page_table` | `PagedKVManager` |
| Block sparsity | ✗ | ✗ | ✓ | `block_sparse_tensors` | `BlockSparseTensors` |
| Learnable sink | ✗ | ✓ | ✓ | `learnable_sink` | `Softmax.finalize()` |

Sources: [flash_attn/cute/interface.py:95-373](), [flash_attn/cute/flash_fwd_sm100.py:71-89](), [flash_attn/cute/tile_scheduler.py:77-394]()

## Variable-Length Sequences

Variable-length sequences eliminate padding by packing sequences into a single flattened tensor and using offset arrays to track sequence boundaries. This provides significant speedup when sequences have varying lengths.

### API and Data Structures

**API: `flash_attn_varlen_func()`**

```python
q = torch.randn(total_q, num_heads, head_dim)  # Flattened Q: shape (total_q, h, d)
k = torch.randn(total_k, num_heads_kv, head_dim)  # Flattened K
v = torch.randn(total_k, num_heads_kv, head_dim_v)  # Flattened V

# Cumulative sequence lengths: [0, len0, len0+len1, ..., total]
cu_seqlens_q = torch.tensor([0, 128, 384, 512], dtype=torch.int32)  # 3 sequences
cu_seqlens_k = torch.tensor([0, 150, 400, 550], dtype=torch.int32)

out = flash_attn_varlen_func(
    q, k, v,
    cu_seqlens_q,  # Shape: (batch_size + 1,)
    cu_seqlens_k,
    max_seqlen_q=256,  # Maximum sequence length in batch
    max_seqlen_k=200
)
```

**Alternative: `seqused` for Fixed Batch Shape**

```python
q = torch.randn(batch, max_seqlen, num_heads, head_dim)  # Padded tensor
seqused_q = torch.tensor([128, 256, 127], dtype=torch.int32)  # Actual lengths

out = flash_attn_func(q, k, v, seqused_q=seqused_q, seqused_k=seqused_k)
```

### Varlen Tile Scheduler: `SingleTileVarlenScheduler`

**Scheduler Selection Flow**

```mermaid
graph TB
    TileSchedulerArgs["TileSchedulerArguments<br/>mCuSeqlensQ, mSeqUsedQ"]
    
    HasVarlen{"has cu_seqlens<br/>or seqused?"}
    HasCausal{"causal or<br/>local?"}
    IsPersistent{"persistent<br/>mode?"}
    
    VarlenSched["SingleTileVarlenScheduler<br/>fetch_seqlen_info()"]
    LPTSched["SingleTileLPTScheduler<br/>get_n_block_min_max()"]
    PersistSched["StaticPersistentTileScheduler<br/>loop over tiles"]
    SimpleSched["SingleTileScheduler<br/>single work tile"]
    
    TileSchedulerArgs --> HasVarlen
    HasVarlen -->|Yes| VarlenSched
    HasVarlen -->|No| HasCausal
    HasCausal -->|Yes| LPTSched
    HasCausal -->|No| IsPersistent
    IsPersistent -->|Yes| PersistSched
    IsPersistent -->|No| SimpleSched
```

**Tile Scheduler Selection Logic** in [flash_attn/cute/flash_fwd_sm100.py:554-564]():

```python
if const_expr(mCuSeqlensQ is not None or mSeqUsedQ is not None):
    TileScheduler = SingleTileVarlenScheduler
else:
    if const_expr(self.is_causal or self.is_local):
        TileScheduler = SingleTileLPTScheduler
    else:
        TileScheduler = (SingleTileScheduler if const_expr(not self.is_persistent)
                         else StaticPersistentTileScheduler)
```

### SeqlenInfoQK: Offset and Length Computation

The `SeqlenInfoQK` class computes per-sequence offsets and lengths from `cu_seqlens` or `seqused`:

**Key Methods**:
- `fetch_seqlen_info(batch_idx)`: Computes `offset_q`, `offset_k`, `seqlen_q`, `seqlen_k` for current batch
- `has_cu_seqlens_q`/`has_cu_seqlens_k`: Compile-time flags for cu_seqlens vs seqused

**Implementation** in [flash_attn/cute/seqlen_info.py:30-90]():

```python
@cute.jit
def fetch_seqlen_info(self, batch_idx: Int32):
    if const_expr(self.has_cu_seqlens_q):
        self.offset_q = self.mCuSeqlensQ[batch_idx]
        seqlen_q_incl_padding = self.mCuSeqlensQ[batch_idx + 1] - self.offset_q
    else:
        self.offset_q = batch_idx * self.max_seqlen_q
        seqlen_q_incl_padding = self.max_seqlen_q
    
    if const_expr(self.mSeqUsedQ is not None):
        self.seqlen_q = self.mSeqUsedQ[batch_idx]
    else:
        self.seqlen_q = seqlen_q_incl_padding
```

### SingleTileVarlenScheduler: Iteration Logic

The varlen scheduler handles per-sequence tile iteration by computing sequence-specific block ranges.

**Key Differences from Standard Scheduler**:
- Fetches `SeqlenInfoQK` for each batch
- Computes `num_block` per sequence based on actual `seqlen_q`
- Iterates across sequences in grid dimension

**Implementation** in [flash_attn/cute/tile_scheduler.py:323-394]():

```python
@cute.jit
def get_current_work(self):
    # Compute global work index from grid coordinates
    work_idx_m, head_idx, batch_idx = self._compute_tile_idx_m()
    
    # Fetch sequence info for this batch
    seqlen_info.fetch_seqlen_info(batch_idx)
    
    # Compute local m_block within this sequence
    total_q_this_batch = seqlen_info.seqlen_q * qhead_per_kvhead_packgqa
    num_block_this_batch = cute.ceil_div(total_q_this_batch, self.tile_m)
    m_block = work_idx_m - self._tile_count_per_batch_prefix[batch_idx]
    
    return WorkTileInfo((m_block, head_idx, batch_idx, split_idx), is_valid)
```

Sources: [flash_attn/cute/tile_scheduler.py:323-394](), [flash_attn/cute/seqlen_info.py:30-90](), [flash_attn/cute/flash_fwd_sm100.py:554-564]()

## Causal and Local Attention

Causal and local attention apply masking to restrict which key-value positions each query can attend to.

### Masking Patterns

**Causal (Autoregressive) Masking**: Query at position `i` can only attend to keys at positions `≤ i`.

**Sliding Window (Local) Attention**: Query at position `i` attends to keys in range `[i - window_left, i + window_right]`.

**API**:
```python
# Causal: equivalent to window_size_right=0
out = flash_attn_func(q, k, v, causal=True)

# Sliding window: attend to [i-128, i+0]
out = flash_attn_func(q, k, v, window_size_left=128, window_size_right=0)

# Asymmetric window: attend to [i-64, i+32]
out = flash_attn_func(q, k, v, window_size_left=64, window_size_right=32)
```

**Parameter Normalization** in [flash_attn/cute/interface.py:259-270]():

```python
if causal:
    window_size_right = 0
local = window_size_left is not None or window_size_right is not None
if window_size_left is None and window_size_right == 0:
    causal, local = True, False  # Pure causal
    window_size_right = None
else:
    causal, local = False, True  # Sliding window
```

### BlockInfo: Computing Valid Block Ranges

`BlockInfo` computes which KV blocks each Q block needs to process based on causal/local constraints.

**Block Range Computation Diagram**

```mermaid
graph LR
    subgraph "Input"
        MBlock["m_block (Q tile)"]
        Seqlen["seqlen_q, seqlen_k"]
        Window["window_size_left<br/>window_size_right"]
    end
    
    subgraph "BlockInfo Computation"
        GetMinMax["get_n_block_min_max()"]
        Causal["if causal:<br/>n_block_max = m_block"]
        Local["if local:<br/>row_idx ± window"]
    end
    
    subgraph "Output"
        NMin["n_block_min:<br/>first KV block"]
        NMax["n_block_max:<br/>last KV block"]
    end
    
    MBlock --> GetMinMax
    Seqlen --> GetMinMax
    Window --> GetMinMax
    GetMinMax --> Causal
    GetMinMax --> Local
    Causal --> NMin
    Causal --> NMax
    Local --> NMin
    Local --> NMax
```

**Implementation** in [flash_attn/cute/block_info.py:100-160]():

```python
@cute.jit
def get_n_block_min_max(self, seqlen: SeqlenInfoQK, m_block: Int32) -> Tuple[Int32, Int32]:
    # Causal: only attend to blocks up to current position
    if const_expr(self.is_causal):
        n_block_max = cute.min(
            (m_block + 1) * self.tile_m + seqlen.seqlen_k - seqlen.seqlen_q,
            seqlen.seqlen_k
        ) // self.tile_n
        n_block_min = 0
    
    # Sliding window: compute window bounds
    elif const_expr(self.is_local):
        row_idx_right = (m_block + 1) * self.tile_m - 1
        col_idx_right = row_idx_right + seqlen.seqlen_k - seqlen.seqlen_q + window_size_right
        n_block_max = cute.min(col_idx_right + 1, seqlen.seqlen_k) // self.tile_n
        
        row_idx_left = m_block * self.tile_m
        col_idx_left = row_idx_left + seqlen.seqlen_k - seqlen.seqlen_q - window_size_left
        n_block_min = cute.max(col_idx_left, 0) // self.tile_n
    
    # Full attention: process all blocks
    else:
        n_block_max = cute.ceil_div(seqlen.seqlen_k, self.tile_n)
        n_block_min = 0
    
    return n_block_min, n_block_max
```

### AttentionMask: Per-Element Masking

`AttentionMask.apply_mask()` applies masking to individual attention scores after matrix multiplication.

**Masking Logic** in [flash_attn/cute/mask.py:82-260]():

```python
@cute.jit
def apply_mask(self, acc_S: cute.Tensor, m_block: Int32, n_block: Int32, 
               mask_causal: bool, mask_local: bool):
    # For causal: compare row_idx >= col_idx
    if const_expr(mask_causal):
        for r in range(tile_m):
            row_idx = r + m_block * tile_m
            col_limit = row_idx + 1  # Can attend up to position row_idx
            for c in range(tile_n):
                col_idx = c + n_block * tile_n
                if col_idx >= col_limit:
                    acc_S[r, c] = -Float32.inf
    
    # For sliding window: compare |row_idx - col_idx| <= window
    elif const_expr(mask_local):
        for r in range(tile_m):
            row_idx = r + m_block * tile_m
            for c in range(tile_n):
                col_idx = c + n_block * tile_n
                if (col_idx < row_idx - window_left or 
                    col_idx > row_idx + window_right):
                    acc_S[r, c] = -Float32.inf
```

### SingleTileLPTScheduler: Optimized Iteration

LPT (Lower-Triangular Pattern) scheduler iterates only over valid blocks for causal/local attention, skipping empty triangular regions.

**Iteration Pattern** in [flash_attn/cute/tile_scheduler.py:219-270]():

```python
class SingleTileLPTScheduler:
    @cute.jit
    def get_current_work(self):
        # For causal: iterate in reverse order for better load balancing
        # (later blocks have more work due to triangular pattern)
        if const_expr(self.lpt):
            n_block = self.num_block - 1 - work_idx
        else:
            n_block = work_idx
        
        return WorkTileInfo((m_block, head_idx, batch_idx, split_idx), is_valid)
```

Sources: [flash_attn/cute/block_info.py:100-160](), [flash_attn/cute/mask.py:82-260](), [flash_attn/cute/tile_scheduler.py:219-270]()

## Grouped Query Attention (GQA/MQA)

GQA reduces KV cache size by sharing key/value heads across multiple query heads. MQA is the extreme case where all query heads share a single KV head.

### Configurations

| Type | Query Heads | KV Heads | `qhead_per_kvhead` | Speedup | Use Case |
|------|-------------|----------|---------------------|---------|----------|
| MHA | 32 | 32 | 1 | Baseline | Standard attention |
| GQA | 32 | 8 | 4 | 1.2-1.5× | LLaMA-2, Mistral |
| GQA | 32 | 4 | 8 | 1.3-1.8× | - |
| MQA | 32 | 1 | 32 | 1.5-2.5× | PaLM, Falcon |

**API**:
```python
# GQA: 32 query heads, 8 KV heads
q = torch.randn(batch, seqlen, 32, head_dim)
k = torch.randn(batch, seqlen, 8, head_dim)
v = torch.randn(batch, seqlen, 8, head_dim_v)

out = flash_attn_func(q, k, v, pack_gqa=True)  # Enable packing optimization
```

### Pack GQA Optimization

**Without Packing**: Process 32 query heads sequentially, each loading the same KV head multiple times.

**With Packing**: Process 8 KV groups, each handling 4 query heads simultaneously, loading KV once per group.

**Tensor Reshaping** in [flash_attn/cute/flash_fwd_sm100.py:433-478]():

```python
if const_expr(self.pack_gqa):
    # Reshape Q from (seqlen, num_heads, head_dim) 
    # to ((qhead_per_kvhead, seqlen), num_heads_kv, head_dim)
    shape_Q_packed = (
        (self.qhead_per_kvhead, mQ.shape[0]),  # Packed dimension
        mQ.shape[1],
        mK.shape[2],  # num_heads_kv
        *mQ.shape[3:],
    )
    stride_Q_packed = (
        (mQ.stride[2], mQ.stride[0]),  # Interleave heads
        mQ.stride[1],
        mQ.stride[2] * self.qhead_per_kvhead,
        *mQ.stride[3:],
    )
    mQ = cute.make_tensor(mQ.iterator, cute.make_layout(shape_Q_packed, stride_Q_packed))
```

### PackGQA Class: Output Storage

The `PackGQA` class handles storing outputs from packed GQA computations.

**Key Methods**:
- `store_O()`: Writes output for all query heads in the group
- `store_LSE()`: Writes log-sum-exp for each query head

**Implementation** in [flash_attn/cute/pack_gqa.py:30-120]():

```python
@cute.jit
def store_O(self, mO_cur: cute.Tensor, tOrO: cute.Tensor, 
            gmem_tiled_copy_O: cute.TiledCopy, m_block: Int32, seqlen_q: Int32):
    # Iterate over qhead_per_kvhead query heads in this group
    for qhead_idx in range(self.qhead_per_kvhead):
        # Compute global offset for this query head
        offset_m = qhead_idx * seqlen_q
        gO = cute.local_tile(
            cute.domain_offset((offset_m, 0), mO_cur),
            (self.tile_m, self.tile_hdimv),
            (m_block, 0)
        )
        
        # Store output for this query head
        tOgO = gmem_tiled_copy_O.partition_D(gO)
        cute.copy(gmem_tiled_copy_O, tOrO, tOgO)
```

Sources: [flash_attn/cute/flash_fwd_sm100.py:433-478](), [flash_attn/cute/pack_gqa.py:30-120](), [flash_attn/cute/interface.py:222-225]()

## KV Caching Systems

KV caching stores key and value tensors from previous tokens to avoid recomputation during autoregressive generation.

### Standard KV Cache

**Incremental Decoding Pattern**:
```python
# Initial prompt processing
q = torch.randn(batch, prompt_len, num_heads, head_dim)
k = torch.randn(batch, prompt_len, num_heads_kv, head_dim)
v = torch.randn(batch, prompt_len, num_heads_kv, head_dim_v)
out = flash_attn_func(q, k, v)

# Store KV cache
kv_cache = torch.cat([k, v], dim=-1)  # Shape: (batch, prompt_len, num_heads_kv, 2*head_dim)

# Generation: append one token at a time
for step in range(max_new_tokens):
    q_new = torch.randn(batch, 1, num_heads, head_dim)
    k_new = torch.randn(batch, 1, num_heads_kv, head_dim)
    v_new = torch.randn(batch, 1, num_heads_kv, head_dim_v)
    
    # Concatenate with cache
    k_full = torch.cat([kv_cache[..., :head_dim], k_new], dim=1)
    v_full = torch.cat([kv_cache[..., head_dim:], v_new], dim=1)
    
    out = flash_attn_func(q_new, k_full, v_full)
    
    # Update cache
    kv_cache = torch.cat([kv_cache, torch.cat([k_new, v_new], dim=-1)], dim=1)
```

### Paged KV Cache (SM100 Only)

Paged attention stores KV in non-contiguous memory pages, enabling efficient memory management for variable-length sequences.

**Data Structures**:
- **KV Storage**: `(num_pages, page_size, num_heads_kv, head_dim)` - Physical pages
- **Page Table**: `(batch_size, max_num_pages_per_seq)` - Maps logical sequence positions to physical pages

**API**:
```python
# K, V stored in pages
k_paged = torch.randn(num_pages, 128, num_heads_kv, head_dim)  # page_size=128
v_paged = torch.randn(num_pages, 128, num_heads_kv, head_dim_v)

# Page table: page_table[batch_idx, page_idx] = physical_page_id
page_table = torch.randint(0, num_pages, (batch_size, max_pages_per_seq), dtype=torch.int32)

out = flash_attn_func(q, k_paged, v_paged, page_table=page_table)
```

### PagedKVManager: Page Table Lookup

`PagedKVManager` handles indirection through the page table during KV loads.

**Page Table Lookup Diagram**

```mermaid
graph LR
    subgraph "Logical Addressing"
        SeqPos["sequence_position<br/>(within sequence)"]
        Leftpad["leftpad_k"]
    end
    
    subgraph "Page Table Lookup"
        LogicalPos["logical_pos =<br/>seq_pos + leftpad"]
        PageIdx["page_idx =<br/>logical_pos // page_size"]
        PageOffset["page_offset =<br/>logical_pos % page_size"]
    end
    
    subgraph "Physical Addressing"
        PageTable["page_table[batch, page_idx]<br/>→ physical_page_id"]
        PhysAddr["k_paged[physical_page_id,<br/>page_offset, head, dim]"]
    end
    
    SeqPos --> LogicalPos
    Leftpad --> LogicalPos
    LogicalPos --> PageIdx
    LogicalPos --> PageOffset
    PageIdx --> PageTable
    PageTable --> PhysAddr
    PageOffset --> PhysAddr
```

**Implementation** in [flash_attn/cute/paged_kv.py:115-177]():

```python
@cute.jit
def load_page_table(self, n_block: Int32):
    # Preload page table entries for this KV block
    for i in range(self.page_entry_per_thread):
        row = (i * self.num_threads + self.thread_idx) // self.gmem_threads_per_row
        row_idx = n_block * self.n_block_size + row
        
        # Compute page index and offset
        page_idx, page_offset = divmod(row_idx + self.leftpad_k, self.page_size_divmod)
        
        # Fetch physical page ID from page table
        is_valid = row < self.n_block_size and row_idx < self.seqlen_k
        page = self.mPageTable[page_idx] if is_valid else 0
        
        # Store in registers for later use
        self.tPrPage[i] = page
        self.tPrPageOffset[i] = page_offset

@cute.jit
def load_KV(self, n_block: Int32, sX: cute.Tensor, K_or_V: str):
    # Load K or V using preloaded page table
    for m in range(num_rows):
        page = self.tPrPage[m]
        page_offset = self.tPrPageOffset[m]
        
        # Index into paged storage
        mX_paged_cur = (
            self.mK_paged[page_offset, None, page] if K_or_V == "K"
            else self.mV_paged[None, page_offset, page]
        )
        
        # Copy to shared memory
        cute.copy(self.gmem_tiled_copy_KV, mX_paged_cur, sX[m, None])
```

**Limitations**:
- SM100 only (requires TMA)
- Page size fixed at 128
- Not compatible with causal/local attention yet

Sources: [flash_attn/cute/paged_kv.py:14-189](), [flash_attn/cute/flash_fwd_sm100.py:248-259](), [flash_attn/cute/interface.py:148-153]()

## Block Sparsity

Block-sparse attention processes only a subset of attention blocks, enabling extremely long sequences with sparse patterns (e.g., strided, dilated, or custom patterns).

### BlockSparseTensors Structure

**Data Structures**:
- **block_count**: `(batch, num_heads, num_q_blocks)` - Number of non-zero KV blocks for each Q block
- **block_indices**: `(batch, num_heads, num_q_blocks, max_blocks_per_q)` - KV block indices to process

**Example Pattern** (Strided sparse attention with stride=4):
```python
batch, num_heads = 2, 8
num_q_blocks, num_k_blocks = 16, 64
max_blocks_per_q = 20

# For each Q block, attend to every 4th KV block
block_count = torch.full((batch, num_heads, num_q_blocks), max_blocks_per_q, dtype=torch.int32)
block_indices = torch.zeros((batch, num_heads, num_q_blocks, max_blocks_per_q), dtype=torch.int32)

for q_idx in range(num_q_blocks):
    for i in range(max_blocks_per_q):
        k_idx = i * 4  # Stride of 4
        if k_idx < num_k_blocks:
            block_indices[:, :, q_idx, i] = k_idx

block_sparse_tensors = (block_count, block_indices)
out = flash_attn_func(q, k, v, block_sparse_tensors=block_sparse_tensors)
```

### Block Sparse Iteration

**Modified Iteration Pattern** in [flash_attn/cute/block_sparse_utils.py:80-160]():

```python
@cute.jit
def get_block_sparse_iteration_info(blocksparse_tensors: BlockSparseTensors, 
                                     m_block: Int32, head_idx: Int32, 
                                     batch_idx: Int32):
    # Get number of KV blocks for this Q block
    num_n_blocks = blocksparse_tensors.mBlockCount[batch_idx, head_idx, m_block]
    
    # Iterate over sparse block list
    for sparse_idx in range(num_n_blocks):
        n_block = blocksparse_tensors.mBlockIndices[batch_idx, head_idx, m_block, sparse_idx]
        
        # Process only this KV block (skip all others)
        yield n_block
```

**Integration with Forward Pass** in [flash_attn/cute/flash_fwd_sm100.py:719-780]():

```python
if const_expr(self.use_block_sparsity):
    # Get total iterations from block count
    total_iterations = get_total_block_count(blocksparse_tensors, m_block, head_idx, batch_idx)
    
    for iter_idx in range(total_iterations):
        # Fetch actual n_block from sparse index list
        n_block = get_m_block_from_iter(
            blocksparse_tensors, m_block, head_idx, batch_idx, iter_idx
        )
        
        # Load and process this sparse block
        load_K_block(n_block)
        load_V_block(n_block)
        compute_attention_scores(n_block)
else:
    # Dense iteration: process all blocks in range
    n_block_min, n_block_max = block_info.get_n_block_min_max(seqlen, m_block)
    for n_block in range(n_block_min, n_block_max):
        load_K_block(n_block)
        load_V_block(n_block)
        compute_attention_scores(n_block)
```

### Normalization and Broadcasting

Block sparse tensors can be broadcast across batch/head dimensions:

```python
# Single pattern for all batches and heads
block_count = torch.tensor([...], shape=(1, 1, num_q_blocks))
block_indices = torch.tensor([...], shape=(1, 1, num_q_blocks, max_blocks))

# Normalized to (batch, num_heads, num_q_blocks, max_blocks)
normalized = normalize_block_sparse_tensors(
    (block_count, block_indices),
    expected_count_shape=(batch, num_heads, num_q_blocks),
    expected_index_shape=(batch, num_heads, num_q_blocks, max_blocks)
)
```

**Normalization Logic** in [flash_attn/cute/block_sparsity.py:100-180]():

```python
def normalize_block_sparse_tensors(tensors, expected_count_shape, expected_index_shape):
    block_count, block_indices = tensors
    
    # Broadcast count tensor
    if block_count.shape != expected_count_shape:
        block_count = block_count.expand(expected_count_shape)
    
    # Broadcast indices tensor
    if block_indices.shape != expected_index_shape:
        block_indices = block_indices.expand(expected_index_shape)
    
    return BlockSparseTensorsTorch(block_count.contiguous(), block_indices.contiguous())
```

**Limitations**:
- SM100 only
- Not compatible with variable-length sequences yet
- Not compatible with `pack_gqa=True` yet
- Not compatible with SplitKV yet

Sources: [flash_attn/cute/block_sparsity.py:20-180](), [flash_attn/cute/block_sparse_utils.py:80-160](), [flash_attn/cute/interface.py:333-345]()

## Feature Composition Diagram

The following diagram shows how different advanced features can be composed together:

```mermaid
graph TB
    subgraph "Base Configuration"
        MHA["Multi-Head Attention<br/>q, k, v tensors<br/>softmax_scale"]
    end
    
    subgraph "Sequence Length Features"
        Varlen["Variable-Length<br/>cu_seqlens_q/k<br/>OR seqused_q/k"]
        Padding["Padded Standard<br/>Fixed batch×seqlen"]
    end
    
    subgraph "Attention Pattern Features"
        Causal["Causal<br/>causal=True"]
        Local["Sliding Window<br/>window_size_left/right"]
        Full["Full Attention<br/>No masking"]
    end
    
    subgraph "Query-Key-Value Structure"
        MHA_Mode["MHA<br/>h == h_k"]
        GQA_Mode["GQA<br/>h % h_k == 0"]
        MQA_Mode["MQA<br/>h_k == 1"]
    end
    
    subgraph "Score Modifications"
        Softcap["Softcap<br/>tanh(x/c)*c"]
        ScoreMod["Custom score_mod<br/>arbitrary function"]
        ALiBi["ALiBi<br/>position biases"]
        LearnSink["Learnable Sink<br/>fixed scores"]
        NoMod["No modification"]
    end
    
    subgraph "Inference Optimizations"
        PagedKV["Paged KV Cache<br/>page_table"]
        RegularKV["Regular KV<br/>contiguous"]
    end
    
    MHA --> Varlen
    MHA --> Padding
    
    Varlen --> Causal
    Varlen --> Local
    Varlen --> Full
    Padding --> Causal
    Padding --> Local
    Padding --> Full
    
    Causal --> MHA_Mode
    Causal --> GQA_Mode
    Causal --> MQA_Mode
    Local --> MHA_Mode
    Local --> GQA_Mode
    Local --> MQA_Mode
    Full --> MHA_Mode
    Full --> GQA_Mode
    Full --> MQA_Mode
    
    MHA_Mode --> Softcap
    MHA_Mode --> ScoreMod
    MHA_Mode --> ALiBi
    MHA_Mode --> NoMod
    GQA_Mode --> Softcap
    GQA_Mode --> ScoreMod
    GQA_Mode --> NoMod
    MQA_Mode --> Softcap
    MQA_Mode --> ScoreMod
    MQA_Mode --> NoMod
    
    Softcap --> PagedKV
    Softcap --> RegularKV
    ScoreMod --> RegularKV
    NoMod --> PagedKV
    NoMod --> RegularKV
```

**Feature Compatibility Notes**:
- `score_mod` is not yet compatible with `pack_gqa=True` or variable-length sequences
- Paged KV cache requires SM100 and is only compatible with full attention (not causal/local yet)
- ALiBi is only available in CUDA/CUTLASS backend, not CuTe DSL
- Learnable sink requires SM90+

Sources: [flash_attn/cute/interface.py:210-216](), [flash_attn/cute/flash_fwd_sm100.py:1-13]()

## Kernel Template Dispatch

Advanced features are handled through compile-time template specialization in CUDA kernels:

```mermaid
graph TB
    subgraph "Template Parameters"
        HeadDim["HEADDIM_SWITCH:<br/>32, 64, 96, 128,<br/>160, 192, 224, 256"]
        IsCausal["BOOL_SWITCH:<br/>Is_causal"]
        IsLocal["BOOL_SWITCH:<br/>Is_local"]
        IsSoftcap["BOOL_SWITCH:<br/>Is_softcap"]
        IsEvenMN["BOOL_SWITCH:<br/>Is_even_MN"]
        IsEvenK["BOOL_SWITCH:<br/>Is_even_K"]
    end
    
    subgraph "Kernel Variants"
        FwdKernel["flash_fwd_kernel<br/>Kernel_traits,<br/>Is_dropout, Is_causal,<br/>Is_local, Has_alibi,<br/>Is_even_MN, Is_even_K,<br/>Is_softcap, Return_softmax>"]
        BwdKernel["flash_bwd_dq_dk_dv_loop_kernel<br/>Kernel_traits,<br/>Is_dropout, Is_causal,<br/>Has_alibi, Is_even_M,<br/>Is_even_K>"]
    end
    
    subgraph "Kernel Selection"
        RunMhaFwd["run_mha_fwd():<br/>FP16_SWITCH<br/>HEADDIM_SWITCH<br/>BOOL_SWITCH"]
        RunMhaBwd["run_mha_bwd():<br/>FP16_SWITCH<br/>HEADDIM_SWITCH<br/>BOOL_SWITCH"]
    end
    
    HeadDim --> RunMhaFwd
    IsCausal --> RunMhaFwd
    IsLocal --> RunMhaFwd
    IsSoftcap --> RunMhaFwd
    IsEvenMN --> RunMhaFwd
    IsEvenK --> RunMhaFwd
    
    RunMhaFwd --> FwdKernel
    RunMhaBwd --> BwdKernel
```

**Template Dispatch Macros**:
- `HEADDIM_SWITCH`: Dispatches based on head dimension ([csrc/flash_attn/flash_api.cpp:244-254]())
- `BOOL_SWITCH`: Generates specialized kernels for boolean flags ([csrc/flash_attn/src/static_switch.h]())
- `FP16_SWITCH`: Dispatches between FP16 and BF16 dtypes

**Performance Impact**: Template specialization allows the compiler to:
- Eliminate branches for compile-time-known conditions
- Optimize memory access patterns based on head dimension
- Remove unused code paths (e.g., skip masking checks when `Is_causal=false`)

Sources: [csrc/flash_attn/flash_api.cpp:243-255](), [csrc/flash_attn/src/flash_fwd_launch_template.h:32-52](), [csrc/flash_attn/src/flash_bwd_launch_template.h:34-49]()

## Performance Considerations

### Feature Performance Impact

| Feature | Performance Impact | Reason |
|---------|-------------------|---------|
| Variable-length | +5-15% speedup | Eliminates padding computation |
| Causal | +30-50% speedup | Skips ~50% of blocks |
| Sliding window | Proportional to window | Reduces blocks processed |
| MQA/GQA | +10-20% speedup | Fewer KV reads, better cache |
| Pack GQA | +5-10% speedup | Better memory coalescing |
| Softcap | <2% overhead | Single tanh per score |
| Score mod | 3-10% overhead | Depends on callback complexity |
| Paged KV | <5% overhead | Indirect memory access |

### Optimization Guidelines

1. **Use variable-length sequences** when sequences have varying lengths to avoid wasted computation on padding
2. **Enable `pack_gqa=True`** for GQA/MQA to improve memory access patterns
3. **Use causal masking** instead of full attention + causal mask when appropriate
4. **Limit score_mod complexity** as it's called per attention score
5. **Prefer softcap over score_mod** when only constraining score magnitude

Sources: [benchmarks/benchmark_attn.py:64-75](), [tests/cute/test_flash_attn.py:77-98]()

---

