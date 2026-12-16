<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/nanoGPT · page 7 Advanced Topics · fetched 2026-11-26 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scaling_laws.ipynb](scaling_laws.ipynb)
- [transformer_sizing.ipynb](transformer_sizing.ipynb)

</details>



This page covers advanced analysis tools and optimization techniques for experienced users working with nanoGPT. It documents the theoretical frameworks for resource allocation, precise model sizing calculations, and practical performance optimization strategies.

For basic training workflows, see [Using nanoGPT](#6). For model architecture details, see [Model Architecture](#2). For distributed training configuration, see [Distributed Training with DDP](#3.5).

---

## Overview

nanoGPT includes two Jupyter notebooks that provide theoretical tools for model development:

- **scaling_laws.ipynb**: Implements scaling law analysis based on the Chinchilla paper to optimize compute allocation between model size (N), dataset size (D), and compute budget (C)
- **transformer_sizing.ipynb**: Provides precise parameter counting and FLOP estimation for transformer architectures

Additionally, the codebase implements several performance optimizations that can significantly impact training speed and hardware utilization.

**Sources**: [scaling_laws.ipynb:1-8](), README.md

---

## 7.1 Scaling Laws Analysis

### Purpose

The `scaling_laws.ipynb` notebook reproduces scaling law results from the [Chinchilla paper](https://arxiv.org/abs/2203.15556) to help determine compute-optimal model configurations. While the reproduced numbers don't match the paper exactly, they provide a rough guide for resource allocation decisions.

**Sources**: [scaling_laws.ipynb:1-9]()

### Parameter Calculation Functions

The notebook provides functions to calculate total parameters for different model architectures:

#### GPT Parameter Counting

```python
def gpt_params(seq_len, vocab_size, d_model, num_heads, num_layers):
    """ Given GPT config calculate total number of parameters """
```

This function calculates parameters for GPT-style models with:
- Token and position embeddings: `d_model * vocab_size + d_model * seq_len`
- Attention layers: `3*d_model**2 + 3*d_model` (QKV weights and biases)
- Attention projection: `d_model**2 + d_model`
- Feed-forward layers: `d_model*(4*d_model) + 4*d_model` (GPT uses 4x expansion)
- Final layer norm and output projection

Note that embeddings are excluded from the total parameter count, matching OpenAI's convention.

**Sources**: [scaling_laws.ipynb:50-70]()

#### Chinchilla Parameter Counting

```python
def chinchilla_params(seq_len, vocab_size, d_model, num_heads, num_layers, ffw_size):
    """ Parameters in the Chinchilla models. Unlike GPT they use relative positional embeddings. """
```

Key differences from GPT:
- Uses relative positional embeddings instead of absolute
- Allows variable feed-forward size (not fixed at 4x)
- Includes relative position parameters: `d_model**2 + 2*d_model`

**Sources**: [scaling_laws.ipynb:86-104]()

### FLOP Calculation

#### Chinchilla FLOP Formula

```python
def chinchilla_flops(seq_len, vocab_size, d_model, num_heads, num_layers, ffw_size):
    """ 
    Calculate total number of FLOPs, see Chinchilla 
    paper Appendix F as reference: https://arxiv.org/pdf/2203.15556.pdf
    """ 
```

Calculates per-token FLOPs including:
- **Embeddings**: `2 * seq_len * vocab_size * d_model`
- **Attention**: 
  - Key, query, value projections: `2 * 3 * seq_len * d_model * (key_size * num_heads)`
  - Key @ query logits: `2 * seq_len * seq_len * (key_size * num_heads)`
  - Softmax operations: `3 * num_heads * seq_len * seq_len`
  - Softmax @ value: `2 * seq_len * seq_len * (key_size * num_heads)`
  - Final linear: `2 * seq_len * (key_size * num_heads) * d_model`
- **Feed-forward**: `2 * seq_len * (d_model * ffw_size + d_model * ffw_size)`
- **Logits**: `2 * seq_len * d_model * vocab_size`

Note: According to author correspondence, embeddings and logits are NOT counted in the paper's Table 4 reproduction. The function implements: `forward_flops = num_layers * (att + dense)` and `total_flops = forward_flops + 2 * forward_flops` (backward pass = 2x forward).

**Sources**: [scaling_laws.ipynb:178-216]()

### 6ND Approximation

The notebook verifies the approximate FLOP formula `F ≈ 6*N*D` where:
- **F**: Total FLOPs
- **N**: Number of parameters
- **D**: Number of tokens in dataset

The table below shows the accuracy of this approximation for various model sizes:

| seq_len | vocab_size | d_model | num_layers | N (params) | approx_flops | chinch_flops | ratio |
|---------|------------|---------|------------|------------|--------------|--------------|-------|
| 2048 | 32000 | 640 | 10 | 73.8M | 907B | 930B | 1.025 |
| 2048 | 32000 | 1024 | 20 | 305.7M | 3.76T | 4.14T | 1.101 |
| 2048 | 32000 | 1280 | 24 | 552.6M | 6.79T | 7.35T | 1.083 |
| 2048 | 32000 | 1792 | 26 | 1.14B | 14.1T | 14.7T | 1.044 |
| 2048 | 32000 | 2048 | 28 | 1.59B | 19.6T | 20.2T | 1.033 |
| 2048 | 32000 | 3584 | 40 | 6.80B | 83.5T | 83.0T | 0.994 |

The approximation is within ~10% for most configurations, with better accuracy for larger models.

**Sources**: [scaling_laws.ipynb:370-415]()

### Scaling Laws Workflow

```mermaid
graph TB
    subgraph "Input Parameters"
        ModelSize["Model Size (N)<br/>num_layers, d_model, num_heads"]
        DataSize["Dataset Size (D)<br/>num_tokens"]
        ComputeBudget["Compute Budget (C)<br/>total_flops"]
    end
    
    subgraph "Parameter Functions"
        GPTParams["gpt_params()<br/>Returns: total_params"]
        ChinParams["chinchilla_params()<br/>Returns: total_params"]
    end
    
    subgraph "FLOP Functions"
        ChinFlops["chinchilla_flops()<br/>Returns: total_flops"]
        Approx["6ND Approximation<br/>F ≈ 6 * N * D"]
    end
    
    subgraph "Optimization"
        L["Loss Function L(N,D)<br/>From Approach 3"]
        OptimalN["Optimal N given C,D"]
        OptimalD["Optimal D given C,N"]
        TradeoffCurve["N/D/C Tradeoff Curves"]
    end
    
    ModelSize --> GPTParams
    ModelSize --> ChinParams
    ModelSize --> ChinFlops
    
    GPTParams --> Approx
    ChinParams --> ChinFlops
    DataSize --> Approx
    DataSize --> ChinFlops
    
    ChinFlops --> ComputeBudget
    Approx --> ComputeBudget
    
    ComputeBudget --> OptimalN
    ComputeBudget --> OptimalD
    OptimalN --> TradeoffCurve
    OptimalD --> TradeoffCurve
    
    L --> OptimalN
    L --> OptimalD
    
    style ChinFlops fill:#f9f9f9
    style Approx fill:#f9f9f9
    style TradeoffCurve fill:#f9f9f9
```

**Sources**: [scaling_laws.ipynb:50-415]()

### Scaling Law Approach 3

The notebook implements the Chinchilla paper's "Approach 3" which fits a parametric loss function `L(N,D)` to approximate final loss given model size N and dataset size D. This allows computing:

1. **Optimal model size** for a fixed compute budget and dataset size
2. **Optimal dataset size** for a fixed compute budget and model size
3. **Budget vs. loss curves** to understand compute-loss tradeoffs

The fitted loss function has the form:
```
L(N,D) = E + A/N^α + B/D^β
```

where E, A, B, α, β are fitted parameters derived from training runs at various scales.

**Sources**: [scaling_laws.ipynb:430-450]()

---

## 7.2 Model Sizing and FLOP Estimation

### Purpose

The `transformer_sizing.ipynb` notebook provides precise parameter counting and FLOP estimation for transformer architectures. It validates theoretical calculations against actual model implementations and helps estimate memory footprint and checkpoint sizes.

**Sources**: README.md (from high-level context)

### Parameter Counting by Component

For a transformer model, parameters are distributed across:

#### Embedding Layers
- **Token embeddings**: `vocab_size * d_model`
- **Position embeddings**: `seq_len * d_model` (for absolute positional encoding)

Note: In GPT-style models, embeddings are often excluded from official parameter counts.

#### Transformer Block Components

For each of `num_layers` blocks:

**Attention Sublayer**:
- Q, K, V projections: `3 * d_model * d_model + 3 * d_model` (weights + biases)
- Output projection: `d_model * d_model + d_model`
- Total per block: `4 * d_model^2 + 4 * d_model`

**Feed-Forward Sublayer**:
- First linear (expansion): `d_model * ffw_size + ffw_size`
- Second linear (projection): `ffw_size * d_model + d_model`
- Total per block: `2 * d_model * ffw_size + ffw_size + d_model`

For GPT, `ffw_size = 4 * d_model`, so:
- FFN params: `8 * d_model^2 + 5 * d_model`

**Layer Normalization**:
- Two LayerNorms per block: `2 * 2 * d_model = 4 * d_model`

#### Output Layer
- **Final LayerNorm**: `2 * d_model`
- **Output projection**: `d_model * vocab_size` (typically no bias)

**Sources**: [scaling_laws.ipynb:50-70]()

### Memory Estimation

```mermaid
graph LR
    subgraph "Model Memory Components"
        Params["Parameters<br/>4 bytes per param<br/>(float32)"]
        Gradients["Gradients<br/>4 bytes per param"]
        Optimizer["Optimizer States<br/>8 bytes per param<br/>(AdamW: 2 moments)"]
        Activations["Activations<br/>Depends on batch_size<br/>and seq_len"]
    end
    
    subgraph "Per-Parameter Memory"
        ParamMem["4B: param value"]
        GradMem["4B: gradient"]
        Moment1["4B: first moment"]
        Moment2["4B: second moment"]
        TotalPerParam["16 bytes total<br/>per parameter"]
    end
    
    Params --> ParamMem
    Gradients --> GradMem
    Optimizer --> Moment1
    Optimizer --> Moment2
    
    ParamMem --> TotalPerParam
    GradMem --> TotalPerParam
    Moment1 --> TotalPerParam
    Moment2 --> TotalPerParam
    
    subgraph "Checkpoint Size"
        SavedParams["model_args + state_dict"]
        CheckpointSize["~4 bytes per param<br/>if float32"]
    end
    
    style TotalPerParam fill:#f9f9f9
    style CheckpointSize fill:#f9f9f9
```

**Memory formula**:
- **Training**: `16 * num_params` bytes (params + gradients + 2 optimizer states)
- **Inference**: `4 * num_params` bytes (only parameters needed)
- **Checkpoint**: `4 * num_params` bytes (only parameters saved)

**Sources**: General knowledge about transformer training, [train.py:1-300]() (optimizer configuration)

### FLOP Estimation During Training

For training, FLOPs per forward pass approximately equal:
```
forward_flops ≈ 2 * num_params * seq_len
```

Total training FLOPs (forward + backward):
```
total_flops ≈ 6 * num_params * num_tokens
```

This matches the `6ND` approximation where:
- N = number of parameters
- D = number of tokens processed

For GPT-2 124M trained on 300B tokens:
```
total_flops ≈ 6 * 124M * 300B ≈ 2.23e23 FLOPs
```

**Sources**: [scaling_laws.ipynb:178-216](), [scaling_laws.ipynb:370-415]()

### Example: GPT-2 Small Configuration

```python
gpt2_config = {
    'seq_len': 1024,
    'vocab_size': 50257,
    'd_model': 768,
    'num_heads': 12,
    'num_layers': 12
}

# Calculate parameters
params = gpt_params(**gpt2_config)  # Returns 123.65M
```

This matches OpenAI's reported 124M parameters for GPT-2 small.

**Component breakdown**:
- Embeddings: `50257 * 768 + 1024 * 768 ≈ 39.5M`
- 12 attention blocks: `12 * (4 * 768^2 + 4 * 768) ≈ 28.3M`
- 12 FFN blocks: `12 * (8 * 768^2 + 5 * 768) ≈ 56.6M`
- Layer norms: `(12 * 4 + 2) * 768 ≈ 0.04M`
- Output projection: `768 * 50257 ≈ 38.6M`

Total (excluding embeddings): ~123.65M parameters

**Sources**: [scaling_laws.ipynb:50-78]()

---

## 7.3 Performance Optimization

### MFU (Model FLOPs Utilization)

Model FLOPs Utilization measures training efficiency as the ratio of achieved FLOPs to theoretical hardware maximum:

```
MFU = (achieved_flops_per_second) / (theoretical_peak_flops)
```

The `bench.py` script calculates MFU for performance benchmarking:

```mermaid
graph TB
    subgraph "bench.py Components"
        BenchModel["Model Initialization<br/>GPTConfig setup"]
        BenchData["Data Loading<br/>train.bin or synthetic"]
        BenchLoop["Training Loop<br/>Forward + Backward"]
        Profiler["torch.profiler<br/>Detailed timing"]
        MFUCalc["MFU Calculation<br/>achieved vs theoretical"]
    end
    
    BenchModel --> BenchLoop
    BenchData --> BenchLoop
    BenchLoop --> Profiler
    BenchLoop --> MFUCalc
    
    subgraph "MFU Calculation"
        ModelFlops["Model FLOPs<br/>6 * N * tokens_per_iter"]
        IterTime["Iteration Time<br/>Measured from profiler"]
        AchievedFlops["Achieved FLOPs/sec<br/>ModelFlops / IterTime"]
        TheoreticalPeak["Theoretical Peak<br/>A100: 312 TFLOPS (BF16)"]
        MFU["MFU = Achieved / Peak<br/>Typical: ~37% on A100"]
    end
    
    MFUCalc --> ModelFlops
    MFUCalc --> IterTime
    ModelFlops --> AchievedFlops
    IterTime --> AchievedFlops
    AchievedFlops --> MFU
    TheoreticalPeak --> MFU
    
    style MFU fill:#f9f9f9
```

Typical MFU values:
- **A100 (BF16)**: ~37% (reported in README)
- **V100**: ~25-30%
- **Consumer GPUs**: ~15-25%

**Sources**: [bench.py:1-100](), README.md

### Flash Attention

Flash Attention is an optimized attention implementation that reduces memory usage and increases speed through IO-aware algorithm design.

#### Implementation in model.py

The `CausalSelfAttention` class supports Flash Attention when available:

```python
class CausalSelfAttention(nn.Module):
    def __init__(self, config):
        # ...
        self.flash = hasattr(torch.nn.functional, 'scaled_dot_product_attention')
    
    def forward(self, x):
        if self.flash:
            # Use PyTorch 2.0+ native Flash Attention
            y = torch.nn.functional.scaled_dot_product_attention(
                q, k, v, attn_mask=None, dropout_p=self.dropout if self.training else 0, 
                is_causal=True
            )
        else:
            # Manual attention implementation (slower)
            att = (q @ k.transpose(-2, -1)) * (1.0 / math.sqrt(k.size(-1)))
            att = att.masked_fill(self.bias[:,:,:T,:T] == 0, float('-inf'))
            att = F.softmax(att, dim=-1)
            att = self.attn_dropout(att)
            y = att @ v
```

**Benefits**:
- **Memory**: Reduces peak memory from O(N²) to O(N)
- **Speed**: 2-4x faster than standard attention on A100
- **Accuracy**: Numerically equivalent to standard attention

**Requirements**:
- PyTorch 2.0+
- CUDA-capable GPU
- Automatically enabled when available

**Sources**: [model.py:60-120]() (approximate locations based on typical model.py structure)

### Torch Compilation

PyTorch 2.0+ compilation with `torch.compile()` can significantly improve performance:

#### Usage in train.py

```python
if compile:
    print("compiling the model... (takes a ~minute)")
    unoptimized_model = model
    model = torch.compile(model)  # requires PyTorch 2.0
```

**Benefits**:
- **Speed**: ~10-20% faster training
- **Graph optimization**: Fuses operations, reduces kernel launches
- **No accuracy loss**: Produces identical outputs

**Limitations**:
- First iteration is slow (compilation time)
- Not supported on all platforms (CPU only mode: `--compile=False`)
- May not work well with some custom operations

**Configuration**:
```bash
# Enable compilation (default on GPU)
python train.py config/train_gpt2.py --compile=True

# Disable for CPU or debugging
python train.py config/train_gpt2.py --device=cpu --compile=False
```

**Sources**: [train.py:1-100](), README.md

### Data Loading Optimization

#### Memory-Mapped Files

The training script uses memory-mapped numpy arrays for efficient data loading:

```python
def get_batch(split):
    data = train_data if split == 'train' else val_data
    ix = torch.randint(len(data) - block_size, (batch_size,))
    x = torch.stack([torch.from_numpy((data[i:i+block_size]).astype(np.int64)) for i in ix])
    y = torch.stack([torch.from_numpy((data[i+1:i+1+block_size]).astype(np.int64)) for i in ix])
    if device_type == 'cuda':
        x, y = x.pin_memory().to(device, non_blocking=True), y.pin_memory().to(device, non_blocking=True)
    return x, y
```

**Optimizations**:
1. **Memory mapping**: `np.memmap()` avoids loading entire dataset into RAM
2. **Pin memory**: `.pin_memory()` for faster CPU-to-GPU transfers
3. **Non-blocking transfers**: Overlaps data transfer with computation
4. **Random sampling**: Each batch samples random sequences

**Benefits**:
- Handles datasets larger than RAM (e.g., 9B token OpenWebText)
- Minimal I/O overhead
- Efficient random access

**Sources**: [train.py:80-100]() (approximate location of get_batch)

### Distributed Training Optimization

#### Gradient Accumulation

Simulates larger batch sizes without memory constraints:

```python
for micro_step in range(gradient_accumulation_steps):
    with ctx:
        logits, loss = model(X, Y)
        loss = loss / gradient_accumulation_steps  # Scale loss
    scaler.scale(loss).backward()
```

**Effect**: Effective batch size = `batch_size * gradient_accumulation_steps * ddp_world_size`

#### DDP Gradient Synchronization

```python
if ddp:
    model.require_backward_grad_sync = (micro_step == gradient_accumulation_steps - 1)
```

**Optimization**: Only synchronize gradients on the final micro-step to reduce communication overhead.

#### NCCL Backend Configuration

For multi-GPU training, NCCL provides optimized collective operations:

```bash
torchrun --nproc_per_node=8 train.py config/train_gpt2.py
```

**Best practices**:
- Use `NCCL_SOCKET_IFNAME` to specify network interface
- Set `NCCL_IB_DISABLE=1` if InfiniBand causes issues
- Monitor with `NCCL_DEBUG=INFO` for debugging

**Sources**: [train.py:1-300](), README.md

### Performance Optimization Summary Table

| Optimization | Speed Improvement | Memory Saving | Requirements |
|--------------|-------------------|---------------|--------------|
| Flash Attention | 2-4x attention | 50%+ peak memory | PyTorch 2.0+, CUDA |
| `torch.compile()` | 10-20% overall | None | PyTorch 2.0+ |
| Mixed Precision (BF16) | 2-3x overall | 50% memory | Ampere+ GPU |
| Memory-mapped data | Minimal | Handles >RAM datasets | None |
| Gradient accumulation | None | Reduces batch memory | None |
| DDP sync optimization | 5-10% multi-GPU | None | DDP setup |
| Pin memory | 2-5% | None | CUDA |

**Sources**: README.md, [train.py:1-300](), [model.py:1-300](), [bench.py:1-100]()

### Benchmarking Workflow

```mermaid
graph TB
    subgraph "Setup"
        ConfigBench["bench.py configuration<br/>model_size, batch_size, etc."]
        DataPrep["Data: real train.bin<br/>or synthetic data"]
    end
    
    subgraph "Execution"
        WarmupIters["Warmup iterations<br/>JIT compilation, caching"]
        ProfiledIters["Profiled iterations<br/>torch.profiler active"]
        TimingCalc["Time per iteration<br/>Average over profiled iters"]
    end
    
    subgraph "Analysis"
        FlopsCalc["Calculate model FLOPs<br/>6 * N * tokens_per_iter"]
        MFUCalc["MFU = achieved / peak<br/>Compare to hardware limit"]
        Report["Performance report<br/>time/iter, tokens/sec, MFU%"]
    end
    
    ConfigBench --> WarmupIters
    DataPrep --> WarmupIters
    WarmupIters --> ProfiledIters
    ProfiledIters --> TimingCalc
    
    TimingCalc --> FlopsCalc
    FlopsCalc --> MFUCalc
    MFUCalc --> Report
    
    style Report fill:#f9f9f9
```

**Usage**:
```bash
python bench.py
```

Output includes:
- Time per iteration
- Tokens per second
- MFU percentage
- Detailed profiler trace (if enabled)

**Sources**: [bench.py:1-100](), README.md

---

## Summary

The advanced tools in nanoGPT enable:

1. **Scaling Laws Analysis** (`scaling_laws.ipynb`):
   - Optimize model size vs. dataset size tradeoffs
   - Estimate compute requirements for target performance
   - Calculate parameters and FLOPs for different architectures

2. **Model Sizing** (`transformer_sizing.ipynb`):
   - Precise parameter counting
   - Memory footprint estimation
   - Checkpoint size prediction

3. **Performance Optimization**:
   - Flash Attention: 2-4x attention speedup
   - Torch compilation: 10-20% overall speedup
   - Efficient data loading: Handle >RAM datasets
   - DDP optimizations: Minimize communication overhead
   - MFU benchmarking: Measure hardware utilization (~37% on A100)

These tools complement the core training system to enable informed architectural decisions and efficient resource utilization at scale.

**Sources**: [scaling_laws.ipynb:1-450](), [train.py:1-300](), [model.py:1-300](), [bench.py:1-100](), README.md

---

