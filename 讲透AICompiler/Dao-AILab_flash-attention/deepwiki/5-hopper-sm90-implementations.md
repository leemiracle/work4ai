<!-- source: DeepWiki mcp.deepwiki.com · repo Dao-AILab/flash-attention · page 5 Hopper (SM90) Implementations · fetched 2026-11-17 -->

# Hopper (SM90) Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [flash_attn/cute/flash_bwd.py](flash_attn/cute/flash_bwd.py)
- [flash_attn/cute/flash_bwd_postprocess.py](flash_attn/cute/flash_bwd_postprocess.py)
- [flash_attn/cute/flash_bwd_preprocess.py](flash_attn/cute/flash_bwd_preprocess.py)
- [flash_attn/cute/flash_bwd_sm100.py](flash_attn/cute/flash_bwd_sm100.py)
- [flash_attn/cute/flash_bwd_sm90.py](flash_attn/cute/flash_bwd_sm90.py)
- [flash_attn/cute/flash_fwd_combine.py](flash_attn/cute/flash_fwd_combine.py)
- [flash_attn/cute/flash_fwd_sm90.py](flash_attn/cute/flash_fwd_sm90.py)
- [flash_attn/cute/tile_scheduler.py](flash_attn/cute/tile_scheduler.py)
- [hopper/benchmark_attn.py](hopper/benchmark_attn.py)
- [hopper/epilogue_fwd.hpp](hopper/epilogue_fwd.hpp)
- [hopper/flash.h](hopper/flash.h)
- [hopper/flash_api.cpp](hopper/flash_api.cpp)
- [hopper/flash_attn_interface.py](hopper/flash_attn_interface.py)
- [hopper/flash_fwd_kernel_sm80.h](hopper/flash_fwd_kernel_sm80.h)
- [hopper/flash_fwd_kernel_sm90.h](hopper/flash_fwd_kernel_sm90.h)
- [hopper/flash_fwd_launch_template.h](hopper/flash_fwd_launch_template.h)
- [hopper/mainloop_fwd_sm90_tma_gmma_ws.hpp](hopper/mainloop_fwd_sm90_tma_gmma_ws.hpp)
- [hopper/named_barrier.hpp](hopper/named_barrier.hpp)
- [hopper/seqlen.h](hopper/seqlen.h)
- [hopper/setup.py](hopper/setup.py)
- [hopper/softmax.h](hopper/softmax.h)
- [hopper/test_flash_attn.py](hopper/test_flash_attn.py)
- [hopper/tile_size.h](hopper/tile_size.h)
- [hopper/utils.h](hopper/utils.h)

</details>



This page documents the two FlashAttention implementations targeting NVIDIA Hopper architecture (SM90, compute capability 9.0). These implementations leverage Hopper-specific hardware features including TMA (Tensor Memory Accelerator), GMMA (Generic Matrix Multiply Accumulate), and warp specialization to achieve optimal performance on H100/H200 GPUs.

**Scope**: This page covers FlashAttention-3 (C++/CUDA) in `hopper/` and FlashAttention-4 SM90 kernels (CuTe DSL) in `flash_attn/cute/`. For Blackwell (SM100) implementations, see [4](#4). For Ampere (SM80) implementations, see [6](#6). For the Python API that dispatches to these kernels, see [3](#3).

## Implementation Overview

FlashAttention provides two distinct Hopper implementations with different trade-offs:

| Feature | FlashAttention-3 (FA3) | FlashAttention-4 SM90 (FA4) |
|---------|------------------------|------------------------------|
| **Language** | C++/CUDA with CUTLASS | Python CuTe DSL |
| **Location** | `hopper/` directory | `flash_attn/cute/flash_*_sm90.py` |
| **Compilation** | Pre-compiled wheels | JIT compilation |
| **Development** | Slower iteration (C++ rebuild) | Rapid iteration (Python DSL) |
| **Stability** | Production-ready | Cutting-edge features |
| **Head dims** | 64, 96, 128, 192, 256 | Same, plus extended support |
| **Features** | Core attention + PagedKV + AppendKV | Core + mask_mod + score_mod + block sparsity |

Both implementations leverage identical Hopper hardware primitives but differ in implementation methodology and feature sets.

**Sources**: [hopper/setup.py:1-300](), [flash_attn/cute/flash_fwd_sm90.py:1-100](), [hopper/flash_api.cpp:1-50]()

## FlashAttention-3 Architecture

### Component Hierarchy

```mermaid
graph TD
    PyInterface["flash_attn_interface.py<br/>_flash_attn_forward<br/>_flash_attn_backward"]
    PyInterface --> TorchOps["torch.ops.flash_attn_3.fwd/bwd"]
    
    TorchOps --> CPPEntry["flash_api.cpp<br/>mha_fwd() / mha_bwd()"]
    
    CPPEntry --> ParamSetup["set_params_fprop()<br/>set_params_dgrad()<br/>Flash_fwd_params"]
    CPPEntry --> LaunchFwd["run_mha_fwd()<br/>ARCH_SWITCH<br/>SPLIT_SWITCH"]
    
    LaunchFwd --> FwdTemplate["flash_fwd_launch_template.h<br/>run_flash_fwd()"]
    
    FwdTemplate --> FwdKernel["flash_fwd_kernel_sm90.h<br/>FlashAttnFwdSm90"]
    FwdKernel --> Mainloop["mainloop_fwd_sm90_tma_gmma_ws.hpp<br/>CollectiveMainloopFwdSm90"]
    FwdKernel --> Epilogue["epilogue_fwd.hpp<br/>CollectiveEpilogueFwd"]
    
    Mainloop --> TMA["TMA Operations<br/>CopyBulkTensorTileG2S<br/>Async loads"]
    Mainloop --> GMMA["GMMA Operations<br/>ss_op_selector<br/>rs_op_selector"]
    Mainloop --> WS["Warp Specialization<br/>Producer/Consumer"]
    
    CPPEntry --> LaunchBwd["run_mha_bwd()"]
    LaunchBwd --> BwdKernel["FlashAttnBwdSm90"]
```

**Sources**: [hopper/flash_attn_interface.py:51-143](), [hopper/flash_api.cpp:367-385](), [hopper/flash_fwd_launch_template.h:28-90](), [hopper/flash_fwd_kernel_sm90.h:28-50](), [hopper/mainloop_fwd_sm90_tma_gmma_ws.hpp:34-60]()

### Forward Pass Kernel Structure

The FA3 forward kernel (`FlashAttnFwdSm90`) orchestrates three main components:

```mermaid
graph LR
    subgraph "FlashAttnFwdSm90"
        Scheduler["TileScheduler<br/>StaticPersistent<br/>DynamicPersistent<br/>VarlenDynamic"]
        Mainloop["CollectiveMainloop<br/>QK^T → Softmax → PV"]
        Epilogue["CollectiveEpilogue<br/>Output write"]
    end
    
    Scheduler -->|work_tile_info| Mainloop
    Mainloop -->|accumulator| Epilogue
    
    subgraph "CollectiveMainloopFwdSm90"
        Producer["Producer Warp<br/>TMA loads Q/K/V<br/>Pipeline management"]
        Consumer["Consumer Warps<br/>GMMA compute<br/>Softmax"]
        NamedBarrier["Named Barriers<br/>QFull/QEmpty<br/>KVFull/KVEmpty"]
        
        Producer -->|barriers| NamedBarrier
        Consumer -->|barriers| NamedBarrier
    end
    
    subgraph "TileShape_MNK"
        BlockM["kBlockM: 64-192"]
        BlockN["kBlockN: 64-192"]
        HeadDim["kHeadDim: 64-256"]
    end
```

**Key template parameters**:
- `kStages`: Pipeline depth (typically 2 for SM90)
- `TileShape_MNK`: `(kBlockM, kBlockN, kHeadDim)` tile dimensions
- `ClusterShape`: `(ClusterM, 1, 1)` for cluster launch
- `MmaPV_is_RS`: Whether P→V GMMA uses register→shared (RS) or shared→shared (SS)
- `IntraWGOverlap`: Enable intra-warpgroup overlapping of operations

**Sources**: [hopper/flash_fwd_kernel_sm90.h:28-100](), [hopper/mainloop_fwd_sm90_tma_gmma_ws.hpp:34-126](), [hopper/tile_size.h:10-50]()

### Warp Specialization Pattern

FA3 implements producer-consumer warp specialization to hide latency:

```mermaid
graph TD
    subgraph "Thread Block (128-384 threads)"
        ProducerWarp["Producer Warp (0)<br/>32 threads"]
        ConsumerWG0["Consumer WG 0<br/>128 threads<br/>Warps 1-4"]
        ConsumerWG1["Consumer WG 1<br/>128 threads<br/>Warps 5-8"]
        ConsumerWG2["Consumer WG 2<br/>128 threads<br/>Warps 9-12"]
    end
    
    ProducerWarp -->|"TMA Q load"| QBuffer["Shared Memory<br/>sQ[kBlockM][kHeadDim][kStages]"]
    ProducerWarp -->|"TMA K load"| KBuffer["Shared Memory<br/>sK[kBlockN][kHeadDim][kStages]"]
    ProducerWarp -->|"TMA V load"| VBuffer["Shared Memory<br/>sV[kBlockN][kHeadDimV][kStages]"]
    
    QBuffer -->|"arrive QFull"| ConsumerWG0
    KBuffer -->|"arrive KVFull"| ConsumerWG0
    VBuffer --> ConsumerWG0
    
    ConsumerWG0 -->|"GMMA S=Q@K^T"| SAccum["Register Accumulators<br/>tSrS"]
    ConsumerWG0 -->|"Softmax P=softmax(S)"| PAccum
    ConsumerWG0 -->|"GMMA O=P@V"| OAccum
    
    ConsumerWG0 -->|"wait QEmpty"| ProducerWarp
    ConsumerWG0 -->|"wait KVEmpty"| ProducerWarp
```

The warp assignment is determined at compile time based on `NumMmaThreads` and `NumProducerThreads`:

- **Producer threads** (1 warp for TMA or 1 warpgroup for non-TMA): Issue TMA loads, manage pipeline barriers
- **Consumer warpgroups** (1-3 warpgroups): Execute GMMA operations, perform softmax, accumulate output

**Sources**: [hopper/mainloop_fwd_sm90_tma_gmma_ws.hpp:119-125](), [hopper/flash_fwd_kernel_sm90.h:180-220]()

### TMA Load Pipeline

The TMA pipeline uses named barriers for synchronization:

```mermaid
sequenceDiagram
    participant P as Producer Warp
    participant B as Named Barriers
    participant S as Shared Memory
    participant C as Consumer Warps
    
    Note over P,C: Stage 0 initialization
    P->>B: arrive_and_expect_tx(QFull_0)
    P->>S: TMA load Q tile 0
    P->>B: arrive_and_expect_tx(KVFull_0)
    P->>S: TMA load K,V tile 0
    
    Note over P,C: Overlapped execution
    P->>B: arrive_and_expect_tx(QFull_1)
    P->>S: TMA load Q tile 1
    C->>B: wait(QFull_0)
    C->>B: wait(KVFull_0)
    C->>C: GMMA S = Q0 @ K0^T
    C->>C: Softmax P = softmax(S)
    P->>B: wait(QEmpty_0)
    P->>B: arrive(QEmpty_0)
    C->>B: wait(KVFull_1)
    C->>C: GMMA O = P @ V0
    P->>B: wait(KVEmpty_0)
    P->>B: arrive(KVEmpty_0)
```

Named barrier IDs are defined in `NamedBarrierEnum`:
- `QueryEmpty/QueryFull`: Q tile synchronization
- `KVEmpty/KVFull`: K,V tile synchronization  
- `OEmpty/OFull`: Output tile synchronization (for split-K)

**Sources**: [hopper/mainloop_fwd_sm90_tma_gmma_ws.hpp:450-550](), [hopper/named_barrier.hpp:1-70]()

### API Layer and Parameter Setup

The C++ API layer in `flash_api.cpp` performs validation, parameter configuration, and kernel dispatch:

```mermaid
graph TD
    PythonCall["Python: flash_attn_func()"]
    PythonCall --> TorchOp["torch.ops.flash_attn_3.fwd()"]
    
    TorchOp --> ValidateInputs["Validate:<br/>- Tensor shapes<br/>- Data types<br/>- Device placement"]
    
    ValidateInputs --> SetParams["set_params_fprop()<br/>Flash_fwd_params"]
    
    SetParams --> ConfigParams["Configure:<br/>- Pointers & strides<br/>- Dimensions<br/>- softmax_scale<br/>- window_size"]
    
    ConfigParams --> Heuristics["Compute heuristics:<br/>- get_pagedkv_tma()<br/>- get_pack_gqa()<br/>- get_num_splits()"]
    
    Heuristics --> ArchSwitch["ARCH_SWITCH(arch)<br/>Dispatch to SM90/SM80"]
    
    ArchSwitch --> TypeSwitch["Type dispatch:<br/>- Element: fp16/bf16/fp8<br/>- HeadDim: 64/96/128/192/256<br/>- Causal/Local/Softcap"]
    
    TypeSwitch --> Launch["run_flash_fwd()<br/>cudaLaunchKernelEx()"]
    
    Launch --> Kernel["FlashAttnFwdSm90::operator()"]
```

**Key parameters** in `Flash_fwd_params`:
- Tensor pointers: `q_ptr`, `k_ptr`, `v_ptr`, `o_ptr`
- Strides: `{q,k,v,o}_{batch,row,head}_stride`
- Dimensions: `b` (batch), `h` (num_heads), `h_k` (num_kv_heads), `seqlen_q/k`, `d` (head_dim)
- Scale: `scale_softmax` (typically `1/sqrt(d)`)
- Masking: `is_causal`, `is_local`, `window_size_left/right`
- Advanced: `softcap`, `p_dropout`, `page_table` (for PagedKV)

**Sources**: [hopper/flash_api.cpp:50-168](), [hopper/flash_api.cpp:367-385](), [hopper/flash.h:37-100]()

## FlashAttention-4 SM90 Kernels

### Architecture Overview

FA4 SM90 kernels are implemented in Python using the CuTe DSL, providing the same Hopper optimizations with a more flexible programming model:

```mermaid
graph TD
    UserCode["User: flash_attn_func()"]
    UserCode --> Dispatch["flash_attn/cute/__init__.py<br/>get_flash_attn_forward()"]
    
    Dispatch --> SelectKernel["Select kernel by arch:<br/>SM80 / SM90 / SM100"]
    
    SelectKernel --> FwdSm90["FlashAttentionForwardSm90<br/>flash_fwd_sm90.py"]
    
    FwdSm90 --> Init["__init__():<br/>- head_dim, tile sizes<br/>- intra_wg_overlap<br/>- mma_pv_is_rs"]
    
    Init --> SetupAttr["_setup_attributes():<br/>- TMA atoms<br/>- Shared layouts<br/>- Tiled MMAs"]
    
    SetupAttr --> Compile["cute.jit decorated<br/>__call__()"]
    
    Compile --> JITCache["JIT compilation:<br/>- Source fingerprint<br/>- Persistent cache<br/>- MLIR → PTX"]
    
    JITCache --> Kernel["kernel() device code:<br/>- Warp specialization<br/>- TMA loads<br/>- GMMA compute"]
    
    subgraph "Kernel Components"
        Producer["producer_warp_fn():<br/>TMA Q/K/V loads"]
        Mainloop["compute_attn():<br/>S=Q@K, P=softmax(S)<br/>O=P@V"]
        Epilogue["epilogue():<br/>Write output"]
    end
    
    Kernel --> Producer
    Kernel --> Mainloop
    Kernel --> Epilogue
```

**Sources**: [flash_attn/cute/flash_fwd_sm90.py:47-100](), [flash_attn/cute/__init__.py:1-300]()

### Forward Pass Implementation

`FlashAttentionForwardSm90` inherits from `FlashAttentionForwardBase` and adds SM90-specific optimizations:

```mermaid
graph LR
    subgraph "Class Hierarchy"
        Base["FlashAttentionForwardBase"]
        Sm90["FlashAttentionForwardSm90"]
        Base --> Sm90
    end
    
    subgraph "Key Methods"
        Init["__init__():<br/>Configure tile sizes,<br/>warp specialization"]
        GetSmemLayout["_get_smem_layout_atom():<br/>warpgroup.make_smem_layout_atom<br/>Returns sQ/sK/sV/sO/sP atoms"]
        GetTiledMma["_get_tiled_mma():<br/>sm90_utils_basic.make_trivial_tiled_mma<br/>Create QK and PV MMAs"]
        SetupPipeline["_setup_pipeline_attributes():<br/>PipelineTmaAsync stages<br/>Named barriers"]
        KernelFn["kernel():<br/>@cute.kernel decorated<br/>Device code entry"]
    end
    
    Init --> GetSmemLayout
    GetSmemLayout --> GetTiledMma
    GetTiledMma --> SetupPipeline
    SetupPipeline --> KernelFn
    
    subgraph "Kernel Execution Flow"
        WarpIdx["warp_idx = arch.warp_idx()"]
        Branch["if warp_idx < num_producer_warps:<br/>producer_warp_fn()<br/>else:<br/>compute_attn()"]
        Sync["Synchronize via barriers"]
        Output["epilogue() write O"]
    end
    
    KernelFn --> WarpIdx
    WarpIdx --> Branch
    Branch --> Sync
    Sync --> Output
```

**Key parameters**:
- `intra_wg_overlap`: Enable overlapping of softmax and V load within a warpgroup
- `mma_pv_is_rs`: Whether P×V MMA uses registers→shared or shared→shared
- `tile_m`, `tile_n`: Tile dimensions (64-192 based on head_dim)
- `Q_stage`, `K_stage`, `V_stage`: Pipeline depths (typically 2)

**Sources**: [flash_attn/cute/flash_fwd_sm90.py:47-200](), [flash_attn/cute/flash_fwd.py:1-300]()

### Backward Pass Implementation

`FlashAttentionBackwardSm90` implements the backward pass with similar warp specialization:

```mermaid
graph TD
    BackwardSm90["FlashAttentionBackwardSm90"]
    
    BackwardSm90 --> InitBwd["__init__():<br/>dtype, head_dim, tile_m/n<br/>Q_stage, dO_stage, PdS_stage<br/>SwapAB flags, AtomLayouts"]
    
    InitBwd --> GetMma["_get_tiled_mma():<br/>- SdP: S=Q@K^T, dP=dO@V^T<br/>- dKV: dV=P^T@dO, dK=dS^T@Q<br/>- dQ: dQ=dS@K"]
    
    GetMma --> SetupSmem["_setup_attributes():<br/>sQ, sK, sV, sdO layouts<br/>sPdS layout (reused)<br/>sdQaccum layout"]
    
    SetupSmem --> KernelBwd["kernel():<br/>Producer: TMA loads<br/>Consumer: Compute gradients<br/>Store dQ/dK/dV"]
    
    subgraph "Gradient Computation"
        PreprocessD["D = (dO * O).sum(-1)"]
        ComputeS["S = Q @ K^T"]
        ComputedP["dP = dO @ V^T"]
        ComputedS["dS = P * (dP - D)"]
        ComputedV["dV += P^T @ dO"]
        ComputedK["dK += dS^T @ Q"]
        ComputedQ["dQ += dS @ K"]
    end
    
    KernelBwd --> PreprocessD
    PreprocessD --> ComputeS
    ComputeS --> ComputedP
    ComputedP --> ComputedS
    ComputedS --> ComputedV
    ComputedS --> ComputedK
    ComputedS --> ComputedQ
```

**Key configuration flags**:
- `SdP_swapAB`: Swap A/B operands in S and dP MMAs (affects register usage)
- `dKV_swapAB`: Swap A/B operands in dK and dV MMAs
- `dQ_swapAB`: Swap A/B operands in dQ MMA
- `AtomLayoutMSdP`, `AtomLayoutNdKV`, `AtomLayoutMdQ`: Warpgroup atom layouts for different MMAs
- `V_in_regs`: Keep V in registers instead of shared memory

**Sources**: [flash_attn/cute/flash_bwd_sm90.py:45-300](), [flash_attn/cute/flash_bwd_sm90.py:249-297]()

### Backward Pass Stages

The backward kernel executes in three stages:

```mermaid
sequenceDiagram
    participant Main as Main Kernel
    participant Pre as Preprocess
    participant Bwd as Backward
    participant Post as Postprocess
    
    Main->>Pre: FlashAttentionBackwardPreprocess
    Note over Pre: Compute D_i = (dO_i ⊙ O_i).sum(-1)
    Pre->>Pre: Store D to mdPsum
    
    Main->>Bwd: FlashAttentionBackwardSm90
    Note over Bwd: Load Q, K, V, dO, LSE, D
    Bwd->>Bwd: For each K tile:<br/>S = Q @ K^T<br/>dP = dO @ V^T<br/>dS = P * (dP - D)<br/>dV += P^T @ dO (accumulate)<br/>dK += dS^T @ Q (accumulate)<br/>dQ += dS @ K (accumulate)
    Bwd->>Bwd: Store dK, dV to global
    Bwd->>Bwd: Store dQ to dQaccum (float32)
    
    Main->>Post: FlashAttentionBackwardPostprocess
    Note over Post: Load dQaccum (float32)
    Post->>Post: Convert to fp16/bf16
    Post->>Post: Store to dQ global
```

The three-stage design allows:
1. **Preprocess**: Compute D once, reused across all backward tiles
2. **Main backward**: Accumulate gradients with high parallelism
3. **Postprocess**: Convert accumulated dQ from fp32 to output dtype

For GQA (grouped query attention), multiple Q heads accumulate into the same dK/dV, requiring fp32 accumulators.

**Sources**: [flash_attn/cute/flash_bwd_preprocess.py:38-100](), [flash_attn/cute/flash_bwd_sm90.py:336-650](), [flash_attn/cute/flash_bwd_postprocess.py:34-100]()

## Hopper-Specific Optimizations

### TMA (Tensor Memory Accelerator)

TMA is a hardware unit on Hopper that performs asynchronous tensor copies between global and shared memory:

**TMA Benefits**:
- **Hardware-accelerated**: DMA engine operates independently of warps
- **Efficient**: Single instruction loads entire tiles
- **Pipelined**: Overlap loads with compute via named barriers
- **Lower register pressure**: Producer warp issues loads, doesn't wait

**FA3 TMA setup** in `mainloop_fwd_sm90_tma_gmma_ws.hpp`:

```cpp
// Create TMA descriptors
auto tma_load_Q = make_tma_copy(
    Copy_Atom<SM90_TMA_LOAD, Element>{},
    layout_Q,                           // Global tensor layout  
    SmemLayoutQ{},                      // Shared memory layout
    TileShape_MNK{},                    // Tile shape
    ClusterShape{}                      // Cluster shape for multicast
);
```

**FA4 TMA setup** in `flash_fwd_sm90.py`:

```python
tma_atom_Q, tma_tensor_Q = cpasync.make_tiled_tma_atom(
    cpasync.CopyBulkTensorTileG2SOp(),  # G2S (global to shared)
    mQ,                                  # Global tensor
    cute.select(sQ_layout, mode=[0, 1]), # Shared layout
    (self.tile_m, self.tile_hdim),      # Tile shape
)
```

TMA operations are synchronized using `mbarrier` (memory barriers):

```python
# Producer warp
pipeline.producer_acquire(stage)
tma_atom_Q.copy(mQ_tile, sQ[stage])  # Issue async TMA load
pipeline.producer_commit(stage)       # Arrive on barrier

# Consumer warps  
pipeline.consumer_wait(stage)         # Wait for TMA complete
# Use sQ[stage] for compute
pipeline.consumer_release(stage)      # Release for next iteration
```

**Sources**: [hopper/mainloop_fwd_sm90_tma_gmma_ws.hpp:240-280](), [flash_attn/cute/flash_fwd_sm90.py:300-400]()

### GMMA (Generic Matrix Multiply Accumulate)

GMMA is Hopper's native matrix multiply instruction, replacing HMMA from Ampere:

**GMMA Features**:
- **Higher throughput**: Up to 2x vs HMMA on same tensor cores
- **Flexible operand sources**: Shared→Shared (SS) or Register→Shared (RS)
- **Warpgroup scope**: Single instruction across 128 threads (4 warps)

**FA3 GMMA configuration**:

```cpp
// Q @ K^T using shared→shared
using TiledMmaQK = decltype(cute::make_tiled_mma(
    cute::GMMA::ss_op_selector<Element, Element, ElementAccum, TileShape_MNK>(),
    Layout<Shape<Int<kBlockM/64>, _1, _1>>{}  // Atom layout
));

// P @ V can use register→shared for lower latency
using TiledMmaPV = decltype(cute::make_tiled_mma(
    cute::GMMA::rs_op_selector<Element, Element, ElementAccum, TileShape_MNK_PV>(),
    Layout<Shape<Int<kBlockM/64>, _1, _1>>{}
));
```

**FA4 GMMA configuration**:

```python
# Shared→Shared QK MMA
tiled_mma_QK = sm90_utils_basic.make_trivial_tiled_mma(
    self.dtype, self.dtype,
    warpgroup.OperandMajorMode.K,  # Q major mode
    warpgroup.OperandMajorMode.K,  # K major mode  
    Float32,                        # Accumulator type
    (self.tile_m, self.tile_n)     # Tile shape
)

# Register→Shared PV MMA (if mma_pv_is_rs)
tiled_mma_PV = sm90_utils_basic.make_trivial_tiled_mma(
    self.dtype, self.dtype,
    warpgroup.OperandMajorMode.K,  # P major mode (from regs)
    warpgroup.OperandMajorMode.MN, # V major mode
    Float32,
    (self.tile_m, self.tile_hdimv)
)
```

The choice between SS and RS modes affects:
- **Register pressure**: RS requires P in registers (higher pressure)
- **Latency**: RS has lower latency (no shared memory write/read for P)
- **Shared memory**: SS requires `sPdS` buffer for P

**Sources**: [hopper/mainloop_fwd_sm90_tma_gmma_ws.hpp:89-117](), [flash_attn/cute/flash_fwd_sm90.py:200-250]()

### Warp Specialization

Warp specialization assigns different roles to warps within a thread block:

**FA3 warp roles**:

```cpp
// Determine warp role
int warp_idx = canonical_warp_idx_sync();
int warp_group_idx = warp_idx / 4;
int producer_warp = 0;  // or NumMmaThreads / 32 if not using TMA

if (warp_idx == producer_warp) {
    producer_warp_fn(tma_load_Q, tma_load_K, tma_load_V, pipeline);
} else {
    consumer_warp_fn(tiled_mma_QK, tiled_mma_PV, pipeline);
}
```

**FA4 warp roles**:

```python
warp_idx = cute.arch.warp_idx()
num_producer_warps = 1  # 1 warp for TMA, 4 warps for non-TMA

if warp_idx < num_producer_warps:
    # Producer: issue TMA loads, manage barriers
    self.producer_warp_fn(...)
else:
    # Consumer: execute GMMA, softmax
    self.compute_attn(...)
```

**Synchronization via named barriers**:

| Barrier Name | Purpose | Participants |
|--------------|---------|--------------|
| `QueryFull` | Q data ready in shared memory | Producer→Consumer |
| `QueryEmpty` | Q buffer can be reused | Consumer→Producer |
| `KVFull` | K,V data ready in shared memory | Producer→Consumer |
| `KVEmpty` | K,V buffers can be reused | Consumer→Producer |
| `ValueEmpty` | V buffer ready for softmax output | Softmax→MMA |

**Sources**: [hopper/flash_fwd_kernel_sm90.h:180-250](), [flash_attn/cute/flash_fwd_sm90.py:500-600](), [hopper/named_barrier.hpp:1-80]()

### Cluster Support

Hopper introduces thread block clusters, allowing multiple CTAs (Cooperative Thread Arrays) to synchronize:

**FA3 cluster configuration**:

```cpp
template <int ClusterM, ...>
struct CollectiveMainloopFwdSm90 {
    using ClusterShape = Shape<Int<ClusterM>, _1, _1>;
    
    // Multicast TMA to all CTAs in cluster
    auto tma_load_Q = make_tma_copy_multicast(
        ...,
        ClusterShape{}  // Broadcast to ClusterM CTAs
    );
};

// Launch with cluster
dim3 cluster_dims(ClusterM, 1, 1);
cutlass::ClusterLauncher::launch(
    kernel, grid, block, smem_size, stream, cluster_dims
);
```

**Cluster benefits**:
- **TMA multicast**: Single TMA load can be multicast to multiple CTAs
- **Shared L2 cache**: CTAs in cluster share L2 cache partition
- **Synchronization**: `cluster_arrive()` / `cluster_wait()` primitives

In practice, FA3 primarily uses `ClusterM=1` (no clustering) because:
- TMA multicast benefits are limited for FlashAttention's access patterns
- Synchronization overhead outweighs benefits for typical configurations
- Single CTA provides sufficient parallelism for most workloads

**Sources**: [hopper/flash_fwd_launch_template.h:51-90](), [hopper/mainloop_fwd_sm90_tma_gmma_ws.hpp:58-75]()

## Tile Size Selection

Both implementations use heuristics to select optimal tile sizes based on head dimension and attention type:

### FA3 Tile Size Logic

```cpp
// From tile_size.h
constexpr std::tuple<int, int, bool, bool> tile_size_fwd_sm90(
    int headdim, int headdim_v, bool is_causal, bool is_local, 
    int element_size, bool v_colmajor, bool paged_kv_non_TMA, bool softcap
) {
    if (headdim <= 64) {
        if (headdim_v == 512) {
            return {64, 64, false, false};  // {kBlockM, kBlockN, RS, IntraWGOverlap}
        } else if (headdim_v > 64) {
            return {is_causal ? 96 : 128, 128, true, true};
        }
        return {is_causal ? 96 : 128, 192, true, true};
    } else if (headdim <= 96) {
        return {64, 128, true, false};
    } else if (headdim <= 128) {
        return {is_causal || is_local || softcap ? 64 : 80, 192, true, true};
    } else if (headdim <= 192) {
        return {64, 128, true, false};
    } else {  // headdim <= 256
        return {64, 128, true, false};
    }
}
```

**Key trade-offs**:
- **Larger tiles**: Better compute efficiency, higher occupancy, but more shared memory
- **Smaller tiles**: Lower latency per tile, better for causal/local, but more overhead
- **RS vs SS**: RS reduces latency but increases register pressure
- **IntraWGOverlap**: Enables overlapping softmax with V load, requires careful orchestration

### FA4 Tile Size Selection

FA4 uses similar logic in Python, allowing runtime configuration:

```python
# Default tile sizes for SM90
if head_dim <= 64:
    tile_m = 128 if not is_causal else 96
    tile_n = 192
elif head_dim <= 96:
    tile_m = 64
    tile_n = 128
elif head_dim <= 128:
    tile_m = 80 if not (is_causal or is_local) else 64
    tile_n = 192
else:  # head_dim <= 256
    tile_m = 64
    tile_n = 128
```

Users can override these defaults via constructor arguments.

**Sources**: [hopper/tile_size.h:10-60](), [flash_attn/cute/flash_fwd.py:100-200]()

## Performance Characteristics

### FA3 vs FA4 on SM90

| Metric | FlashAttention-3 | FlashAttention-4 SM90 |
|--------|------------------|------------------------|
| **Peak Performance** | ~95% of theoretical TFLOPS | ~90-95% of theoretical TFLOPS |
| **Compilation** | Pre-compiled at install | JIT compilation (cached) |
| **First Run** | Immediate execution | 1-5s JIT overhead (once) |
| **Memory Usage** | Optimal shared memory layouts | Optimal shared memory layouts |
| **Feature Completeness** | Core + PagedKV + AppendKV | Core + masks + block sparsity |
| **Debugging** | Requires CUDA profiler | Python-level stack traces |
| **Iteration Speed** | Slow (C++ rebuild) | Fast (DSL changes) |

Both implementations achieve near-identical performance on standard attention workloads. FA4 adds flexibility for research, while FA3 provides production stability.

### When to Use Each Implementation

**Use FlashAttention-3** when:
- Running production workloads requiring maximum stability
- Using PagedKV or AppendKV features
- Deploying to environments where JIT compilation is restricted
- Minimizing first-run latency is critical

**Use FlashAttention-4 SM90** when:
- Experimenting with custom attention variants (mask_mod, score_mod)
- Implementing block-sparse attention patterns
- Rapid prototyping of new attention mechanisms
- Requiring Python-level debugging capabilities

**Sources**: [hopper/flash_api.cpp:367-470](), [flash_attn/cute/__init__.py:1-200](), [hopper/benchmark_attn.py:1-300]()

## Configuration Flags and Build Options

### FA3 Build Flags

FA3 compilation can be customized via environment variables:

| Flag | Default | Description |
|------|---------|-------------|
| `FLASHATTENTION_DISABLE_BACKWARD` | FALSE | Disable backward pass kernels |
| `FLASHATTENTION_DISABLE_SPLIT` | FALSE | Disable split-K attention |
| `FLASHATTENTION_DISABLE_PAGEDKV` | FALSE | Disable paged KV cache |
| `FLASHATTENTION_DISABLE_LOCAL` | FALSE | Disable local/windowed attention |
| `FLASHATTENTION_DISABLE_SOFTCAP` | FALSE | Disable softcapping |
| `FLASHATTENTION_DISABLE_PACKGQA` | FALSE | Disable packed GQA |
| `FLASHATTENTION_DISABLE_HDIM64` | FALSE | Disable head_dim=64 kernels |
| `FLASHATTENTION_DISABLE_HDIM96` | FALSE | Disable head_dim=96 kernels |
| `FLASHATTENTION_DISABLE_HDIM128` | FALSE | Disable head_dim=128 kernels |
| `FLASHATTENTION_DISABLE_HDIM192` | FALSE | Disable head_dim=192 kernels |
| `FLASHATTENTION_DISABLE_HDIM256` | FALSE | Disable head_dim=256 kernels |
| `FLASHATTENTION_DISABLE_HDIMDIFF64` | FALSE | Disable head_dim_v ≠ head_dim for d=64 |
| `FLASHATTENTION_DISABLE_HDIMDIFF192` | FALSE | Disable head_dim_v ≠ head_dim for d=192 |

These flags reduce binary size by excluding unused kernel instantiations.

**Example**:
```bash
# Build FA3 with only head_dim=128, no backward
FLASHATTENTION_DISABLE_BACKWARD=TRUE \
FLASHATTENTION_DISABLE_HDIM64=TRUE \
FLASHATTENTION_DISABLE_HDIM96=TRUE \
FLASHATTENTION_DISABLE_HDIM192=TRUE \
FLASHATTENTION_DISABLE_HDIM256=TRUE \
pip install hopper/
```

**Sources**: [hopper/setup.py:51-73](), [hopper/setup.py:89-118]()

### FA4 Configuration

FA4 SM90 kernels support runtime configuration through constructor arguments:

```python
from flash_attn.cute.flash_fwd_sm90 import FlashAttentionForwardSm90

fwd_kernel = FlashAttentionForwardSm90(
    head_dim=128,
    head_dim_v=128,
    tile_m=80,              # Override default tile size
    tile_n=192,
    intra_wg_overlap=True,  # Enable intra-warpgroup overlap
    mma_pv_is_rs=True,      # Use register-shared for P×V
    Q_stage=2,              # Pipeline depth
    K_stage=2,
    V_stage=2,
    # ... other parameters
)
```

No recompilation required—changes take effect immediately (after JIT cache invalidation if needed).

**Sources**: [flash_attn/cute/flash_fwd_sm90.py:47-100]()

## Testing and Validation

Both implementations share the same test suite, validating numerical correctness against PyTorch reference:

### Test Structure

```python
# hopper/test_flash_attn.py
@pytest.mark.parametrize("dtype", [torch.bfloat16, torch.float16])
@pytest.mark.parametrize("mha_type", ["mha", "mqa", "gqa"])
@pytest.mark.parametrize("causal", [False, True])
@pytest.mark.parametrize("d", [64, 96, 128, 192, 256])
def test_flash_attn_output(seqlen_q, seqlen_k, d, causal, ...):
    # Generate random Q, K, V tensors
    q, k, v = generate_qkv(batch_size, seqlen_q, seqlen_k, nheads, d, dtype)
    
    # Compute reference using PyTorch
    out_ref, _ = attention_ref(q, k, v, causal=causal)
    
    # Compute with FlashAttention-3
    out = flash_attn_func(q, k, v, causal=causal)
    
    # Validate numerical accuracy
    # Tolerance: 2× PyTorch numerical error + floating point noise
    pt_error = (out_ref + 0.3 - 0.3 - out_ref).abs().max()
    assert (out - out_ref).abs().max() <= 2 * pt_error + atol
```

**Validation criteria**:
- **Forward pass**: Output within 2-3× PyTorch numerical error
- **Backward pass**: Gradients within 2-3× PyTorch numerical error  
- **LSE (log-sum-exp)**: Exact match to reference softmax computation
- **Deterministic mode**: Bit-exact reproducibility across runs

**Sources**: [hopper/test_flash_attn.py:167-349](), [flash_attn/cute/tests/test_flash_attn.py:1-500]()

---

